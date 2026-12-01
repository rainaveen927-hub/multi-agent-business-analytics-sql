from typing import Any, Literal
from pydantic import BaseModel, Field


class IntentOutput(BaseModel):
    business_goal: str
    metrics: list[str] = Field(default_factory=list)
    dimensions: list[str] = Field(default_factory=list)
    filters: dict[str, Any] = Field(default_factory=dict)
    analysis_types: list[str] = Field(default_factory=list)
    is_sufficient: bool
    missing_information: list[str] = Field(default_factory=list)
    follow_up_question: str | None = None
    assumptions: list[str] = Field(default_factory=list)


class PlanStep(BaseModel):
    step_id: int
    task: str
    purpose: str
    required_tables: list[str] = Field(default_factory=list)
    expected_columns: list[str] = Field(default_factory=list)
    depends_on: list[int] = Field(default_factory=list)


class PlanOutput(BaseModel):
    steps: list[PlanStep]
    chart_recommendation: str
    analysis_strategy: str


class SQLGenerationOutput(BaseModel):
    sql_query: str
    explanation: str
    expected_columns: list[str] = Field(default_factory=list)


class Finding(BaseModel):
    title: str
    description: str
    evidence: str


class AnalysisOutput(BaseModel):
    summary: str
    findings: list[Finding] = Field(default_factory=list)
    root_causes: list[str] = Field(default_factory=list)
    anomalies: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)


class ChartSpecification(BaseModel):
    chart_type: Literal["line", "bar", "horizontal_bar", "scatter", "pie", "none"] = "none"
    title: str = ""
    x_column: str | None = None
    y_column: str | None = None
    color_column: str | None = None
