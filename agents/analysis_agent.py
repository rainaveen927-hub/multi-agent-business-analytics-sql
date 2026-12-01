import json
from numbers import Number
from core.llm import get_llm
from core.state import AnalyticsState
from models.schemas import AnalysisOutput, ChartSpecification


def summarize_rows(rows: list[dict], max_preview: int = 50) -> dict:
    columns = list(rows[0].keys()) if rows else []
    numeric_summary = {}
    for column in columns:
        values = [r.get(column) for r in rows if isinstance(r.get(column), Number) and not isinstance(r.get(column), bool)]
        if values:
            numeric_summary[column] = {
                "minimum": min(values), "maximum": max(values),
                "average": sum(values) / len(values), "total": sum(values),
            }
    return {
        "row_count": len(rows),
        "columns": columns,
        "numeric_summary": numeric_summary,
        "data_preview": rows[:max_preview],
    }


def analysis_agent(state: AnalyticsState) -> dict:
    llm = get_llm().with_structured_output(AnalysisOutput, method="json_schema")
    summary = summarize_rows(state["result_rows"])
    prompt = f"""
You are a Business Analysis Agent. Analyze only the supplied result.
Identify KPIs, top/bottom performers, trends and supported anomalies.
State root causes only when contributor evidence supports them; otherwise call them likely drivers
or say more data is required. Every finding needs concrete evidence. Recommendations must follow findings.

QUESTION:
{state['question']}
INTENT:
{json.dumps(state['intent'], indent=2)}
SQL:
{state['sql_query']}
RESULT SUMMARY:
{json.dumps(summary, indent=2, default=str)}
"""
    output = llm.invoke(prompt)
    return {"analysis": output.model_dump(), "status": "Business analysis completed"}


def chart_planning_agent(state: AnalyticsState) -> dict:
    llm = get_llm().with_structured_output(ChartSpecification, method="json_schema")
    prompt = f"""
Choose one chart using exact available column names.
Time series=line; category comparison=bar; long labels=horizontal_bar;
two numeric variables=scatter; small share breakdown=pie; otherwise none.
QUESTION: {state['question']}
COLUMNS: {state['result_columns']}
SAMPLE: {json.dumps(state['result_rows'][:10], default=str)}
"""
    output = llm.invoke(prompt)
    return {"chart_specification": output.model_dump(), "status": "Chart selected"}
