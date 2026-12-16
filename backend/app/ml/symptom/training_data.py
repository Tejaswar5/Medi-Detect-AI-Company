import pandas as pd


REQUIRED_SPLITS = {"train", "validation", "test"}


def get_training_rows(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    required_columns = {"patient_id", "split", "disease"}
    missing_columns = sorted(required_columns.difference(df.columns))
    if missing_columns:
        raise ValueError(
            "Refusing to train without patient-grouped train/validation/test data. "
            f"Missing columns: {', '.join(missing_columns)}."
        )

    split_names = df["split"].astype(str).str.strip().str.casefold()
    if set(split_names.unique()) != REQUIRED_SPLITS:
        raise ValueError(
            "Dataset split column must contain exactly train, validation, and test."
        )

    patient_ids = df["patient_id"]
    if patient_ids.isna().any() or patient_ids.astype(str).str.strip().eq("").any():
        raise ValueError("Patient identifiers must be present for every record.")

    grouped_splits = df.assign(_split=split_names).groupby("patient_id")["_split"].nunique()
    if grouped_splits.gt(1).any():
        raise ValueError("Patient leakage detected across dataset splits.")

    labels_by_split = {
        split: set(df.loc[split_names.eq(split), "disease"].astype(str))
        for split in REQUIRED_SPLITS
    }
    if any(not labels for labels in labels_by_split.values()):
        raise ValueError("Train, validation, and test splits must not be empty.")
    if any(labels != labels_by_split["train"] for labels in labels_by_split.values()):
        raise ValueError(
            "Every disease label must be represented in all three splits."
        )

    training_rows = df.loc[split_names.eq("train")].copy()
    summary = {
        split: int(split_names.eq(split).sum())
        for split in ("train", "validation", "test")
    }
    return training_rows, summary
