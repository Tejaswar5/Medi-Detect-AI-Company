import re
import pandas as pd


def normalize_text(text):
    """
    Clean and normalize symptom text.
    """

    if pd.isna(text):
        return ""

    text = str(text).lower()

    # Replace hyphens with spaces
    text = text.replace("-", " ")

    # Remove special characters
    text = re.sub(r"[^a-z0-9\s]", " ", text)

    # Remove extra spaces
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def load_dataset(dataset_path):

    df = pd.read_csv(dataset_path)

    required_columns = [
        "disease_id",
        "disease",
        "symptoms",
        "organ_affected",
        "system",
        "symptom_count",
        "recommended_tests"
    ]

    for column in required_columns:

        if column not in df.columns:

            raise ValueError(
                f"Required column missing: {column}"
            )

    return df


def prepare_symptoms(df):

    df["symptoms_clean"] = (
        df["symptoms"]
        .fillna("")
        .apply(normalize_text)
    )

    return df