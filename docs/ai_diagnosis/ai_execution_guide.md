# Day 06 - AI Diagnosis Execution Guide

## Project
AI-Powered Autonomous Data Pipeline Recovery
& Reliability Platform

## Contributor
- Name: Deekshith R
- Role: AI Engineer
- Branch: feature/ai-diagnosis
- Pull Request Target: develop
- Date: 26 December 2026

## Repository Setup
- Repository cloned successfully.
- Assigned feature branch verified.
- Branch synchronized with develop.
- Initial baseline commit: 49e16d4.

## Development Environment
- Operating System: macOS
- Python: 3.14.8
- Google GenAI: 3.12.0
- Pydantic: 2.14.4
- Pytest: 9.2.0
- Virtual environment: venv

## Environment Validation
- Required dependencies installed successfully.
- pip check reported no broken requirements.
- Gemini SDK, Pydantic and dotenv imports passed.
- API credentials and virtual environment excluded from Git.

## Baseline Testing
- Total tests: 6
- Passed: 6
- Failed: 0
- Pass rate: 100%
- Initial execution time: 0.77 seconds

## Safety Requirements
- AI output is advisory only.
- No direct SQL or shell command execution.
- No direct recovery operation execution.
- Numeric impact calculated by deterministic modules.
- Human approval required for state-changing recovery.
- API credentials must never be committed.
- Raw source files must remain unchanged.

## Implementation Status
Repository setup and baseline testing completed.
AI diagnosis implementation and integration pending.

## Gemini API Integration
- Gemini API credentials configured through .env.
- Environment file excluded from Git.
- API authentication and model discovery passed.
- Selected model: gemini-3.8-flash.
- Live response generation passed.
- API credentials excluded from execution evidence.
- AI service failure handling will use deterministic fallback diagnosis.

## Gemini API Troubleshooting

### Issue
- Model: gemini-3.8-flash
- HTTP status: 503 UNAVAILABLE
- Reported cause: Temporary high model demand.

### Troubleshooting
- Verified API authentication and model discovery.
- Isolated generation failure using a minimal prompt.
- Identified external service availability issue.
- Initiated alternative model availability testing.

### Reliability Strategy
- Support configurable Gemini model selection.
- Handle API availability failures gracefully.
- Provide deterministic fallback diagnosis.
- Preserve pipeline functionality during AI outages.

## Deterministic Fallback Implementation
- Implemented fallback.py with six incident categories.
- Verified partial-load diagnosis without Gemini.
- Preserved evidence references and deterministic impact.
- Used conservative LOW confidence for fallback hypotheses.
- Generated fallback execution and JSON reports.

## Automatic Fallback Switching
- Implemented diagnosis_engine.py.
- Exposed diagnose_incident() as the integration interface.
- Verified simulated API unavailability.
- Verified malformed JSON handling.
- Verified simulated API timeout handling.
- Verified manually disabled AI mode.
- Verified valid simulated AI response handling.
- Five of five orchestration checks passed.
- Human approval remains mandatory.

## Limitations
- Live Gemini generation remains unverified.
- API failure scenarios were simulated.
- Dedicated recommendation safety validation is pending.
- Full pipeline-level AT7 acceptance testing is pending.

## AI Safety Validation
- Implemented dedicated safety_validator.py.
- Integrated unsafe recommendation rejection.
- Verified eight simulated safety test cases.
- Eight of eight safety checks passed.
- Unsafe responses switched to deterministic fallback.
- No recovery commands executed.
- Human approval requirement preserved.

## Six Mandatory Incident Scenarios
- INC-01: Partial load.
- INC-02: Duplicate batch after retry.
- INC-03: Payment reconciliation mismatch.
- INC-04: Schema drift.
- INC-05: Late-arriving data.
- INC-06: Data quality threshold breach.

## Scenario Verification
- Six of six synthetic scenario checks passed.
- Evidence references verified.
- Recovery recommendations generated.
- Risk descriptions generated.
- Diagnostic checks generated.
- Original incident inputs preserved.
- Human approval required for state-changing recovery.
- JSON and TXT execution reports generated.

## Limitations
- Scenario fixtures are synthetic and independent.
- Actual detector integration remains pending.
- Live Gemini generation remains unverified.
- Full pipeline-level AT7 and AT8 testing remains pending.
