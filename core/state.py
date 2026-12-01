from typing import Any, TypedDict


class AnalyticsState(TypedDict, total=False):
    question: str
    original_question: str
    clarification_count: int
    follow_up_question: str
    intent: dict[str, Any]
    schema_context: str
    plan: dict[str, Any]
    sql_query: str
    sql_explanation: str
    sql_error: str | None
    sql_retry_count: int
    result_columns: list[str]
    result_rows: list[dict[str, Any]]
    analysis: dict[str, Any]
    chart_specification: dict[str, Any]
    final_report: str
    status: str
