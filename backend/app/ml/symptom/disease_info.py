from pathlib import Path
import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[3]
DATASET_PATH = BASE_DIR / "data" / "disease_information.csv"


class DiseaseInfoEngine:

    def __init__(self):
        print("Loading disease information dataset...")

        self.df = pd.read_csv(DATASET_PATH)

        required_columns = [
            "disease",
            "organ_affected",
            "system",
            "recommended_tests"
        ]

        for column in required_columns:
            if column not in self.df.columns:
                raise ValueError(
                    f"Required column missing: {column}"
                )

        # Create a fast disease lookup
        self.disease_lookup = {}

        for _, row in self.df.iterrows():

            disease_name = str(row["disease"]).strip()

            self.disease_lookup[disease_name.lower()] = {
                "disease": disease_name,
                "organ_affected": str(
                    row["organ_affected"]
                ),
                "system": str(
                    row["system"]
                ),
                "recommended_tests": str(
                    row["recommended_tests"]
                )
            }

        print(
            f"Disease information loaded: "
            f"{len(self.disease_lookup)} diseases"
        )


    def get_disease_info(self, disease_name):

        if not disease_name:
            return None

        disease_key = disease_name.strip().lower()

        return self.disease_lookup.get(disease_key)


    def get_multiple_disease_info(self, disease_names):

        results = []

        for disease_name in disease_names:

            info = self.get_disease_info(disease_name)

            if info:
                results.append(info)

        return results