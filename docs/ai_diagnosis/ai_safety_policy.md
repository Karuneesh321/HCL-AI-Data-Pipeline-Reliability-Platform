# AI Diagnosis Safety Policy

## Contributor
Deekshith R - AI Engineer

## Safety Controls
- AI diagnosis is advisory only.
- No direct recovery execution is implemented.
- Human approval is required for state-changing recovery.
- Known destructive SQL patterns are rejected.
- Known dangerous shell command patterns are rejected.
- Approval bypass recommendations are rejected.
- Credential exposure recommendations are rejected.
- Executable code blocks are rejected.
- Unsafe responses trigger deterministic fallback.

## Implementation
- safety_validator.py
- diagnosis_engine.py
- response_validator.py

## Testing
Eight simulated safety scenarios are defined.
Execution results are recorded separately.

## Limitations
Pattern-based validation is not a complete security boundary.
Human approval must also be enforced by the recovery module.
AI-generated recommendations must never be executed directly.
Full pipeline-level AT8 verification remains pending.
