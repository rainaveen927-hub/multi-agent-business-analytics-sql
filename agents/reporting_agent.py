import json
from core.llm import get_llm
from core.state import AnalyticsState


def reporting_agent(state: AnalyticsState) -> dict:
    prompt = f"""
You are an Executive Reporting Agent. Produce concise Markdown with exactly these sections:
# Business Summary
# Key Findings
# Root-Cause Analysis
# Actionable Recommendations
# Methodology and Limitations
Use simple professional language, cite values from evidence, expose no credentials,
and clearly say when root cause is not conclusive. Mention assumptions from intent.

QUESTION:
{state['question']}
INTENT:
{json.dumps(state['intent'], indent=2)}
ANALYSIS:
{json.dumps(state['analysis'], indent=2)}
SQL EXPLANATION:
{state.get('sql_explanation', '')}
CHART:
{json.dumps(state['chart_specification'], indent=2)}
"""
    response = get_llm().invoke(prompt)
    return {"final_report": response.content, "status": "Final report generated"}
