from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class Evidence(BaseModel):
    evidence_id: str
    source_file: str
    description: str
    observed_value: str | int | float | None
    expected_value: str | int | float | None


class IncidentInput(BaseModel):
    model_config = ConfigDict(extra="allow")

    incident_id: str = Field(min_length=1)
    run_id: str = Field(min_length=1)
    incident_type: str = Field(min_length=1)

    pipeline_status: Literal[
        "FAILED", "WARNING", "SUCCESS", "UNKNOWN"
    ]

    affected_records: int = Field(ge=0)
    business_impact_amount: float = Field(
        ge=0, allow_inf_nan=False
    )
    pipeline_criticality: int = Field(ge=1, le=5)

    evidence: list[Evidence | str]


class DiagnosisResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    incident_id: str
    summary: str = Field(min_length=1)
    evidence_refs: list[str]
    likely_cause: str = Field(min_length=1)
    recommended_actions: list[str]
    risks: list[str]

    confidence: Literal["HIGH", "MEDIUM", "LOW"]

    next_diagnostic_checks: list[str]


class DiagnosisResult(DiagnosisResponse):
    diagnosis_mode: Literal[
        "GEMINI", "DETERMINISTIC_FALLBACK"
    ]

    requires_human_approval: Literal[True] = True
