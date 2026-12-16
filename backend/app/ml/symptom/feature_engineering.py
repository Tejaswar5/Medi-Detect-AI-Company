import re
import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[3]

DATASET_PATH = (
    BASE_DIR
    / "data"
    / "disease_information.csv"
)


def normalize_symptom(symptom: object) -> str:
    """
    Normalize an individual symptom.
    """

    if symptom is None or pd.isna(symptom):
        return ""

    symptom = str(symptom).casefold().strip()

    symptom = symptom.replace("-", " ")

    symptom = re.sub(
        r"[^a-z0-9\s]",
        " ",
        symptom
    )

    symptom = re.sub(
        r"\s+",
        " ",
        symptom
    )

    return symptom.strip()


def extract_symptoms(symptom_text):
    """
    Convert semicolon-separated symptoms
    into a clean list.
    """

    if pd.isna(symptom_text):
        return []

    symptoms = str(symptom_text).split(";")

    cleaned = []

    for symptom in symptoms:

        symptom = normalize_symptom(symptom)

        if symptom:
            cleaned.append(symptom)

    return cleaned


def load_dataset():

    df = pd.read_csv(DATASET_PATH)

    df["symptom_list"] = (
        df["symptoms"]
        .apply(extract_symptoms)
    )

    return df


def build_symptom_vocabulary(df):

    vocabulary = set()

    for symptoms in df["symptom_list"]:

        for symptom in symptoms:

            vocabulary.add(symptom)

    return sorted(vocabulary)


def create_feature_matrix(df, vocabulary):

    feature_data = []

    for symptoms in df["symptom_list"]:

        symptom_set = set(symptoms)

        row = []

        for symptom in vocabulary:

            if symptom in symptom_set:
                row.append(1)
            else:
                row.append(0)

        feature_data.append(row)

    X = pd.DataFrame(
        feature_data,
        columns=vocabulary
    )

    return X


if __name__ == "__main__":

    print("=" * 70)
    print("MediDetect AI - Symptom Feature Engineering")
    print("=" * 70)

    df = load_dataset()

    print("\nDataset rows:")
    print(len(df))

    vocabulary = build_symptom_vocabulary(df)

    print("\nUnique symptoms:")
    print(len(vocabulary))

    print("\nFirst 30 symptoms:")

    for symptom in vocabulary[:30]:
        print("-", symptom)

    X = create_feature_matrix(
        df,
        vocabulary
    )

    print("\nFeature matrix shape:")
    print(X.shape)

    print("\nFirst row:")
    print(X.iloc[0])

    print("\nDisease:")
    print(df.iloc[0]["disease"])

    print("\nSymptoms:")
    print(df.iloc[0]["symptom_list"])

    print("\nFeature engineering completed.")