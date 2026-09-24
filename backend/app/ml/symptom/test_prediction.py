from app.ml.symptom.predict import (
    SymptomPredictionEngine
)


print("=" * 70)
print("MediDetect AI - Symptom Prediction Test")
print("=" * 70)


engine = SymptomPredictionEngine()


symptoms = [
    "fatigue",
    "weakness",
    "pale skin",
    "shortness of breath",
    "dizziness",
    "headache"
]


print("\nInput symptoms:")

for symptom in symptoms:
    print("-", symptom)


results = engine.predict(
    symptoms,
    top_k=5
)


print("\nTop Predictions:")
print("-" * 50)


for index, result in enumerate(
    results,
    start=1
):

    print(
        f"{index}. "
        f"{result['disease']} "
        f"-> "
        f"{result['confidence'] * 100:.2f}%"
    )


print("\nPrediction test completed.")