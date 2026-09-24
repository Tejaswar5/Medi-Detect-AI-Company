from app.services.ai_recommendation import AIRecommendationService


print("=" * 70)
print("MediDetect AI - AI Recommendation Test")
print("=" * 70)


service = AIRecommendationService()


result = service.generate_recommendations(
    disease="Iron Deficiency Anemia",
    age=25,
    gender="Male",
    symptoms=[
        "fatigue",
        "weakness",
        "pale skin",
        "shortness of breath",
        "dizziness",
        "headache"
    ]
)


print("\nAI Recommendations:")
print("-" * 50)

print("\nFood Recommendations:")
for item in result["food_recommendations"]:
    print("-", item)


print("\nPrecautions:")
for item in result["precautions"]:
    print("-", item)


print("\nGeneral Guidance:")
for item in result["general_guidance"]:
    print("-", item)


print("\nWhen To Seek Medical Help:")
for item in result["when_to_seek_medical_help"]:
    print("-", item)


print("\nAI recommendation test completed.")