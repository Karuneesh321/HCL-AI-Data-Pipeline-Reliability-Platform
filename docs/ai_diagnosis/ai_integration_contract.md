# AI Diagnosis Integration Contract

## Contributor
Deekshith R - AI Engineer

## Upstream Dependencies
- Deterministic incident detection engine
- Pipeline observability engine
- Severity and incident prioritisation engine

## Evidence Object
- evidence_id
- source_file
- description
- observed_value
- expected_value

## Deterministic Business Impact
- Business impact values must originate from Python/SQL.
- AI must not generate or modify numeric impact values.
- Existing severity and priority fields must be preserved.

## AI Output Requirements
- incident_id
- summary
- evidence_refs
- likely_cause
- recommended_actions
- risks
- confidence

## Safety Boundaries
- AI output is advisory only.
- Evidence references must be validated.
- Unsupported hypotheses must be clearly labelled.
- AI cannot execute SQL or shell commands.
- AI cannot directly execute recovery operations.
- State-changing recovery requires human approval.

## Downstream Integration
Validated AI diagnosis is supplied to the recovery
planning module and the incident dashboard.

## Status
Initial contract requirements documented.
Full input schema and function interface verification pending.
