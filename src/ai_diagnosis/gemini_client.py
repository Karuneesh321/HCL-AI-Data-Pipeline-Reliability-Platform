import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from src.ai_diagnosis.models import (
    IncidentInput,
    DiagnosisResponse,
)
from src.ai_diagnosis.prompt_builder import (
    SYSTEM_INSTRUCTIONS,
    build_prompt,
)


class GeminiDiagnosisError(RuntimeError):
    pass


class GeminiDiagnosisClient:

    def __init__(self, model=None):
        load_dotenv()

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise GeminiDiagnosisError(
                "Gemini API key not configured"
            )

        self.model = model or os.getenv(
            "GEMINI_MODEL", "gemini-3.8-flash"
        )

        self.client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=30000
            ),
        )

    def diagnose(self, incident: IncidentInput) -> str:

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=build_prompt(incident),
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTIONS,
                    temperature=0.1,
                    response_mime_type="application/json",
                    response_schema=DiagnosisResponse,
                ),
            )

            if not response.text:
                raise GeminiDiagnosisError(
                    "Empty Gemini response"
                )

            return response.text

        except GeminiDiagnosisError:
            raise

        except Exception as exc:
            raise GeminiDiagnosisError(
                f"Gemini request failed: "
                f"{type(exc).__name__}"
            ) from exc
