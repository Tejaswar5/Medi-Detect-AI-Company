import os
import json

from groq import Groq


class AIRecommendationService:

    def __init__(self):
        # Read the Groq API key from an environment variable.
        # This works with backend/.env locally and with
        # environment variables provided by the deployment platform.
        api_key = os.getenv("GROQ_API_KEY", "").strip()

        if not api_key:
            raise RuntimeError(
                "Groq AI service is not configured. "
                "Set the GROQ_API_KEY environment variable."
            )

        # Read the model from an environment variable so it can
        # be changed during deployment without modifying source code.
        self.model = os.getenv(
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

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You provide safe general healthcare "
                        "information."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.2,
            max_tokens=800
        )

        content = response.choices[0].message.content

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