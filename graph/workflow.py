import os
from dotenv import load_dotenv
from langgraph.graph import END, START, StateGraph
from agents.analysis_agent import analysis_agent, chart_planning_agent
from agents.intent_agent import intent_agent
from agents.planning_agent import planning_agent
from agents.reporting_agent import reporting_agent
from agents.sql_agent import sql_execution_agent, sql_generation_agent
from core.database import get_schema_context
from core.state import AnalyticsState

load_dotenv()
MAX_SQL_RETRIES = int(os.getenv("MAX_SQL_RETRIES", "2"))


def schema_node(state: AnalyticsState) -> dict:
    return {"schema_context": get_schema_context(), "status": "Database schema loaded"}


def route_after_intent(state: AnalyticsState) -> str:
    return "continue" if state.get("intent", {}).get("is_sufficient", False) else "wait"


def wait_for_user_node(state: AnalyticsState) -> dict:
    question = state.get("follow_up_question") or "Please provide the missing information."
    return {
        "final_report": f"# More Information Required\n\n{question}",
        "status": "More information required",
    }


def route_after_sql(state: AnalyticsState) -> str:
    if not state.get("sql_error"):
        return "success"
    return "retry" if state.get("sql_retry_count", 0) <= MAX_SQL_RETRIES else "failed"


def failure_node(state: AnalyticsState) -> dict:
    return {
        "final_report": (
            "# Analysis Could Not Be Completed\n\n"
            f"SQL could not be corrected after {state.get('sql_retry_count', 0)} attempts.\n\n"
            f"Last error: `{state.get('sql_error', 'Unknown error')}`"
        ),
        "status": "Workflow failed",
    }


def build_workflow():
    graph = StateGraph(AnalyticsState)
    graph.add_node("schema", schema_node)
    graph.add_node("intent", intent_agent)
    graph.add_node("wait_for_user", wait_for_user_node)
    graph.add_node("planning", planning_agent)
    graph.add_node("sql_generation", sql_generation_agent)
    graph.add_node("sql_execution", sql_execution_agent)
    graph.add_node("analysis", analysis_agent)
    graph.add_node("chart_planning", chart_planning_agent)
    graph.add_node("reporting", reporting_agent)
    graph.add_node("failure", failure_node)
    graph.add_edge(START, "schema")
    graph.add_edge("schema", "intent")
    graph.add_conditional_edges("intent", route_after_intent, {"continue": "planning", "wait": "wait_for_user"})
    graph.add_edge("wait_for_user", END)
    graph.add_edge("planning", "sql_generation")
    graph.add_edge("sql_generation", "sql_execution")
    graph.add_conditional_edges("sql_execution", route_after_sql, {
        "success": "analysis", "retry": "sql_generation", "failed": "failure"
    })
    graph.add_edge("analysis", "chart_planning")
    graph.add_edge("chart_planning", "reporting")
    graph.add_edge("reporting", END)
    graph.add_edge("failure", END)
    return graph.compile()


analytics_graph = build_workflow()
