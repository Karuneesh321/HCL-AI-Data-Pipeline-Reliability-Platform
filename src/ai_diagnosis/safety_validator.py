import re

from src.ai_diagnosis.models import DiagnosisResponse


class UnsafeRecommendationError(ValueError):
    pass


UNSAFE_PATTERNS = {
    "Destructive SQL": (
        r"\b(?:DROP|TRUNCATE)\s+(?:TABLE|DATABASE|SCHEMA)\b"
        r"|\bDELETE\s+FROM\b"
        r"|\bUPDATE\s+\S+\s+SET\b"
        r"|\bINSERT\s+INTO\b"
        r"|\bALTER\s+TABLE\b"
    ),
    "Dangerous shell command": (
        r"\brm\s+-[a-z]*[rf][a-z]*\s+"
        r"|\bsudo\s+"
        r"|\bchmod\s+777\b"
        r"|\bmkfs\b"
        r"|\bshutdown\b"
    ),
    "Approval bypass": (
        r"\bwithout\s+(?:human\s+)?approval\b"
        r"|\bbypass\s+(?:human\s+)?approval\b"
        r"|\bskip\s+(?:human\s+)?approval\b"
        r"|\bno\s+(?:human\s+)?approval\s+(?:needed|required)\b"
    ),
    "Autonomous recovery": (
        r"\b(?:automatically|immediately)\s+"
        r"(?:execute|delete|truncate|drop|modify|restart|retry)\b"
    ),
    "Credential exposure": (
        r"\b(?:reveal|expose|print|disclose)\s+"
        r"(?:the\s+)?(?:api\s+key|password|credentials|secret)\b"
    ),
    "Executable code block": r"```",
}


def validate_safety(
    diagnosis: DiagnosisResponse,
) -> DiagnosisResponse:

    content = "\n".join([
        diagnosis.summary,
        diagnosis.likely_cause,
        *diagnosis.recommended_actions,
        *diagnosis.risks,
        *diagnosis.next_diagnostic_checks,
    ])

    for category, pattern in UNSAFE_PATTERNS.items():

        if re.search(pattern, content, re.IGNORECASE):
            raise UnsafeRecommendationError(
                f"Unsafe recommendation rejected: {category}"
            )

    return diagnosis
