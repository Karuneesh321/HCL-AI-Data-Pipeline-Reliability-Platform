# AI Diagnosis - Team Integration Guide

## Contributor
Deekshith R - AI Engineer

## Public Interface

from src.ai_diagnosis import diagnose_incident

diagnosis = diagnose_incident(incident, use_ai=True)

## Deterministic Mode

diagnosis = diagnose_incident(incident, use_ai=False)

## Input
Accepts an incident dictionary conforming to the
shared incident contract.

## Output Fields
- incident_id
- summary
- evidence_refs
- likely_cause
- recommended_actions
- risks
- confidence
- next_diagnostic_checks
- diagnosis_mode
- requires_human_approval
- fallback_reason

## Proposed Integration

integrated_record = {
    **incident,
    "ai_diagnosis": diagnosis
}

The original incident remains unchanged.

## Diagnosis Modes
- GEMINI
- DETERMINISTIC_FALLBACK

## Integration Rules
- Preserve deterministic severity and priority.
- Preserve deterministic business impact.
- Never execute AI recommendations directly.
- Require human approval for state-changing recovery.
- Use likely_cause as the advisory root-cause explanation.
- Keep Gemini credentials outside Git.
- Use deterministic mode for offline testing.

## Verified Automated Testing
- AI unit tests: 53/53 passed.
- Full regression tests: 59/59 passed.
- Full regression execution time: 1.20 seconds.

## Outstanding Verification
- Live Gemini generation.
- Actual incident detector integration.
- Recovery approval enforcement.
- End-to-end AT7 and AT8 acceptance.
