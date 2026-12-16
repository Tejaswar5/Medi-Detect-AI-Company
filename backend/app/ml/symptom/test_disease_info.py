from app.ml.symptom.disease_info import DiseaseInfoEngine


print("=" * 70)
print("MediDetect AI - Disease Information Test")
print("=" * 70)


engine = DiseaseInfoEngine()


disease_name = "Iron Deficiency Anemia"


print("\nSearching for:")
print(disease_name)


result = engine.get_disease_info(disease_name)


if result:

    print("\nDisease Information:")
    print("-" * 50)

    print("Disease:")
    print(result["disease"])

    print("\nOrgan Affected:")
    print(result["organ_affected"])

    print("\nSystem:")
    print(result["system"])

    print("\nRecommended Tests:")
    print(result["recommended_tests"])

else:

    print("\nDisease not found.")


print("\nDisease information test completed.")