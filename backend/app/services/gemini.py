import json

from app.schemas.analysis import RiskFinding
from app.schemas.architecture import Architecture


class GeminiTrustAnalyzer:
    def __init__(self, api_key: str | None, model: str) -> None:
        self.api_key = api_key
        self.model = model

    async def analyze(self, architecture: Architecture) -> list[RiskFinding]:
        if not self.api_key:
            raise ValueError("Gemini API Key (GEMINI_API_KEY) is required. Mocking has been completely removed.")

        from google import genai

        print(f"\n[GEMINI CLIENT] Calling real Gemini API model '{self.model}' with architecture '{architecture.name}'...")
        client = genai.Client(api_key=self.api_key)
        prompt = self._build_prompt(architecture)
        
        try:
            response = client.models.generate_content(model=self.model, contents=prompt)
            print("[GEMINI CLIENT] Successfully received response from Gemini API!")
            return self._parse_response(response.text or "", architecture)
        except Exception as e:
            print(f"[GEMINI CLIENT] ERROR: Failed calling Gemini API: {str(e)}")
            raise RuntimeError(f"Failed calling Gemini API (Model: {self.model}): {str(e)}")

    def _build_prompt(self, architecture: Architecture) -> str:
        return (
            "You are a security architect reviewing a multi-agent AI system. "
            "Return a raw JSON array of findings with id, title, severity, explanation, "
            "mitigation, affected_agents, category. Do not include markdown formatting or blocks. "
            "Analyze trust boundaries, privilege escalation, prompt injection propagation, "
            "sensitive tools, and agent communication risks.\n\n"
            f"Architecture:\n{architecture.model_dump_json(indent=2)}"
        )

    def _parse_response(self, text: str, architecture: Architecture) -> list[RiskFinding]:
        try:
            start = text.find("[")
            end = text.rfind("]") + 1
            payload = json.loads(text[start:end])
            return [RiskFinding(**item) for item in payload]
        except Exception as e:
            raise ValueError(f"Failed parsing Gemini API response as a JSON array of RiskFindings. Response text: {text}. Error: {str(e)}")
