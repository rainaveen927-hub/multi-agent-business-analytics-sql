import json
from core.llm import get_llm
from core.state import AnalyticsState
from models.schemas import PlanOutput


def planning_agent(state: AnalyticsState) -> dict:
    llm = get_llm().with_structured_output(PlanOutput, method="json_schema")
    prompt = f"""
You are the Planning Agent. Create 1 to 4 executable analytical steps.
Use only supplied schema tables. Do not write SQL. Keep dependencies explicit.
The final data must support the requested analysis and a useful chart.

QUESTION:
{state['question']}
INTENT:
{json.dumps(state['intent'], indent=2)}
SCHEMA:
{state['schema_context']}
"""
    output = llm.invoke(prompt)
    return {"plan": output.model_dump(), "status": "Analysis plan created"}
