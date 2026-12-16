import json
import time
import logging

from groq import Groq
from app.config import get_env


logger = logging.getLogger(__name__)
EMPTY_RECOMMENDATIONS = {
    "food_recommendations": [],
    "precautions": [],
    "general_guidance": [
        "General AI guidance is temporarily unavailable. Continue with educational information and seek qualified medical advice for concerning symptoms."
    ],
    "when_to_seek_medical_help": [
        "Seek urgent medical care for severe symptoms, breathing difficulty, chest pain, or any rapidly worsening condition."
    ],
}


class AIRecommendationService:

    def __init__(self):
        # Read the Groq API key from an environment variable.
        # This works with backend/.env locally and with
        # environment variables provided by the deployment platform.
        api_key = (get_env("GROQ_API_KEY", "") or "").strip()

        if not api_key:
            self.client = None
            self.model = (get_env("GROQ_MODEL", "openai/gpt-oss-120b") or "").strip()
            return

        # Read the model from an environment variable so it can
        # be changed during deployment without modifying source code.
        self.model = get_env(
            "GROQ_MODEL",
            "openai/gpt-oss-120b"
        ).strip()

        if not self.model:
            self.model = "openai/gpt-oss-120b"

        self.client = Groq(
            api_key=api_key
        )

    def generate_recommendations(
        self,
        disease,
        age,
        gender,
        symptoms=None
    ):
        if self.client is None:
            return dict(EMPTY_RECOMMENDATIONS)

        symptoms_text = (
            ", ".join(symptoms)
            if symptoms
            else "Not provided"
        )

        prompt = f"""
You are an AI healthcare information assistant.

A machine-learning screening system has identified the following
possible condition:

Disease: {disease}
Patient age: {age}
Patient gender: {gender}
Reported symptoms: {symptoms_text}

Provide general health information related to this possible condition.

Return ONLY valid JSON with exactly these fields:

{{
    "food_recommendations": [],
    "precautions": [],
    "general_guidance": [],
    "when_to_seek_medical_help": []
}}

Rules:
- Give general informational guidance only.
- Do not claim that the patient definitely has the disease.
- Do not prescribe medicines or dosages.
- Do not replace a doctor or medical professional.
- Food suggestions should be general and reasonable.
- Precautions should be practical and general.
- Keep each list concise.
"""

        last_error = None
        for attempt in range(3):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "You provide safe general healthcare information."},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.2,
                    max_tokens=800,
                    timeout=float(get_env("GROQ_TIMEOUT_SECONDS", "20")),
                )
                content = response.choices[0].message.content
                break
            except Exception as exc:
                last_error = exc
                logger.warning("Groq request failed (attempt %s/3)", attempt + 1)
                if attempt < 2:
                    time.sleep(0.25 * (attempt + 1))
        else:
            logger.warning("Groq is unavailable after bounded retries: %s", type(last_error).__name__)
            return dict(EMPTY_RECOMMENDATIONS)

        try:
            return json.loads(content)

        except json.JSONDecodeError:

            return {
                "food_recommendations": [],
                "precautions": [],
                "general_guidance": [
                    content
                ],
                "when_to_seek_medical_help": []
            }