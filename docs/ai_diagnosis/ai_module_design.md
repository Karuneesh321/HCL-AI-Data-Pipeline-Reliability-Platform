# AI Diagnosis Module Design

## Contributor
Deekshith R - AI Engineer

## Objective
Provide evidence-grounded root-cause diagnosis and
advisory recovery recommendations for pipeline incidents.

## Components
- models.py: Pydantic input and output schemas.
- prompt_builder.py: Evidence-grounded prompt construction.
- gemini_client.py: Gemini API integration (planned).
- response_validator.py: Response validation (planned).
- fallback.py: Deterministic fallback (planned).
- safety_validator.py: Recommendation safety checks (planned).
- diagnosis_engine.py: Module orchestration (planned).

## Input Contract
Uses the shared incident contract without renaming fields.
Preserves deterministic business impact and severity.

## Output Contract
Structured diagnosis includes incident identification,
summary, evidence references, likely cause, recommended
actions, risks, confidence and additional diagnostic checks.

## Safety
AI is advisory only. Human approval is mandatory for
state-changing recovery. No direct execution is permitted.

## Fallback
Deterministic fallback will support diagnosis when the
Gemini API is unavailable or returns invalid responses.

## Implementation Status
Initial schema and prompt builder implementation.
Runtime validation and integration testing pending.
