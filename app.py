import pandas as pd
import streamlit as st
from core.database import test_connection
from graph.workflow import analytics_graph
from utils.charts import create_chart

st.set_page_config(page_title="Multi-Agent Business Analytics", page_icon="📊", layout="wide")


def init_state():
    defaults = {
        "awaiting_user_input": False,
        "original_question": "",
        "follow_up_question": "",
        "clarification_count": 0,
        "result": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def run_graph(question: str, original: str, clarification_count: int) -> dict:
    return analytics_graph.invoke({
        "question": question,
        "original_question": original,
        "clarification_count": clarification_count,
        "sql_retry_count": 0,
        "sql_error": None,
        "status": "Started",
    }, config={"recursion_limit": 25})


def display_result(result: dict):
    if result.get("status") == "Workflow failed":
        st.error(result["status"])
    else:
        st.success(result.get("status", "Completed"))
    st.markdown(result.get("final_report", ""))
    rows = result.get("result_rows", [])
    if rows:
        st.subheader("Visualization")
        fig = create_chart(rows, result.get("chart_specification", {}))
        if fig is not None:
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No suitable visualization was selected.")
        st.subheader("Query Result")
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    with st.expander("Agent Execution Details"):
        st.markdown("### Intent")
        st.json(result.get("intent", {}))
        st.markdown("### Plan")
        st.json(result.get("plan", {}))
        st.markdown("### Generated SQL")
        st.code(result.get("sql_query", ""), language="sql")
        st.markdown("### SQL Explanation")
        st.write(result.get("sql_explanation", ""))
        st.markdown("### Analysis")
        st.json(result.get("analysis", {}))


init_state()
st.title("📊 Multi-Agent Business Analytics")
st.caption("Local Ollama + LangGraph + MySQL Northwind")

with st.sidebar:
    st.header("Five-agent workflow")
    st.markdown("1. Intent Understanding\n2. Planning\n3. SQL Generation\n4. Analysis\n5. Reporting")
    try:
        info = test_connection()
        st.success("MySQL connected")
        st.write("Database:", info.get("database_name"))
        st.write("User:", info.get("connected_user"))
    except Exception as exc:
        st.error(f"MySQL connection failed: {exc}")

samples = [
    "",
    "Which product categories generated the highest revenue?",
    "Show monthly revenue trends.",
    "Which customers contributed the most revenue?",
    "Which employees generated the highest revenue?",
    "Show product performance.",
    "Why did sales decline?",
]
selected = st.selectbox("Sample question", samples, disabled=st.session_state.awaiting_user_input)
question = st.text_area(
    "Ask a business question", value=selected, height=110,
    disabled=st.session_state.awaiting_user_input,
    placeholder="Example: Show the top 10 products by revenue."
)

if st.button("Run Multi-Agent Analysis", type="primary", use_container_width=True,
             disabled=st.session_state.awaiting_user_input):
    if not question.strip():
        st.warning("Enter a business question.")
    else:
        try:
            with st.spinner("Agents are analyzing the request..."):
                result = run_graph(question.strip(), question.strip(), 0)
            if result.get("status") == "More information required":
                st.session_state.awaiting_user_input = True
                st.session_state.original_question = question.strip()
                st.session_state.follow_up_question = result.get("follow_up_question", "Please provide more information.")
                st.session_state.clarification_count = 1
                st.rerun()
            else:
                st.session_state.result = result
        except Exception as exc:
            st.error(f"Workflow failed: {exc}")

if st.session_state.awaiting_user_input:
    st.markdown("---")
    st.subheader("Additional Information Required")
    st.info(st.session_state.follow_up_question)
    answer = st.text_input("Your answer", placeholder="Enter the missing information")
    c1, c2 = st.columns(2)
    with c1:
        continue_clicked = st.button("Continue Analysis", type="primary", use_container_width=True)
    with c2:
        cancel_clicked = st.button("Cancel", use_container_width=True)

    if continue_clicked:
        if not answer.strip():
            st.warning("Please answer the question.")
        else:
            combined = f"""Original business request:
{st.session_state.original_question}

Follow-up question:
{st.session_state.follow_up_question}

User answer:
{answer.strip()}

Treat this as one complete analytical request."""
            try:
                with st.spinner("Continuing the analysis..."):
                    result = run_graph(combined, st.session_state.original_question,
                                       st.session_state.clarification_count)
                if result.get("status") == "More information required":
                    st.session_state.follow_up_question = result.get("follow_up_question", "Please provide one more detail.")
                    st.session_state.clarification_count += 1
                    st.rerun()
                else:
                    st.session_state.awaiting_user_input = False
                    st.session_state.original_question = ""
                    st.session_state.follow_up_question = ""
                    st.session_state.clarification_count = 0
                    st.session_state.result = result
                    st.rerun()
            except Exception as exc:
                st.error(f"Workflow failed: {exc}")

    if cancel_clicked:
        st.session_state.awaiting_user_input = False
        st.session_state.original_question = ""
        st.session_state.follow_up_question = ""
        st.session_state.clarification_count = 0
        st.rerun()

if st.session_state.result and not st.session_state.awaiting_user_input:
    display_result(st.session_state.result)
