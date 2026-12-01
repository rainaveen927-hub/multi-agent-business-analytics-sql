import os
from core.llm import get_llm
from core.state import AnalyticsState
from models.schemas import IntentOutput

MAX_CLARIFICATIONS = int(os.getenv("MAX_CLARIFICATIONS", "2"))


def intent_agent(state: AnalyticsState) -> dict:
    count = state.get("clarification_count", 0)
    llm = get_llm().with_structured_output(IntentOutput, method="json_schema")
    prompt = f"""
You are the Intent Understanding Agent in a business analytics platform.
Extract the analytical requirement and decide whether essential information is missing.

USER REQUEST:
{state['question']}

CLARIFICATION COUNT: {count}
MAXIMUM CLARIFICATIONS: {MAX_CLARIFICATIONS}

Business areas: revenue, orders, units sold, products, categories, customers,
employees, suppliers, countries, regions and shipping.
Standard definitions:
- Revenue = order-detail unit price * quantity * (1 - discount)
- Order count = distinct order IDs
- Units sold = sum of quantity
- Average order value = revenue / distinct orders

Ask one short follow-up question only when ambiguity would materially change the SQL,
such as an unclear KPI, comparison target, grouping, or essential period.
Do not ask when a safe standard definition or the full available date range can be used.
If count >= {MAX_CLARIFICATIONS}, continue with reasonable defaults and record assumptions.
If insufficient, set is_sufficient=false and provide exactly one follow_up_question.
If sufficient, set is_sufficient=true and extract metrics, dimensions, filters and analysis types.
"""
    output = llm.invoke(prompt)
    if count >= MAX_CLARIFICATIONS and not output.is_sufficient:
        data = output.model_dump()
        data["is_sufficient"] = True
        data["assumptions"] = data.get("assumptions", []) + [
            "Reasonable business defaults were applied after the clarification limit."
        ]
        data["follow_up_question"] = None
    else:
        data = output.model_dump()
    return {
        "intent": data,
        "follow_up_question": data.get("follow_up_question") or "",
        "status": "Intent understood" if data["is_sufficient"] else "More information required",
    }
