# Model Training and Evaluation

## Current symptom-model status

Do not retrain or deploy a candidate from the current `backend/data/disease_information.csv`. The audit found 644 disease-profile rows for 611 labels; 581 labels have only one row, and the file has no patient/encounter identifiers or train/validation/test assignment. It is not a clinical patient dataset and cannot support patient-independent evaluation or probability calibration.

Run the non-destructive audit first:

```powershell
cd backend
.\venv\Scripts\python.exe -m app.ml.symptom.audit_dataset
```

The command writes `backend/reports/symptom_dataset_quality_report.json` and a mechanical review copy at `backend/reports/disease_information_cleaned.csv`. The original CSV is not changed. The review copy preserves every source row and column, adds normalized symptom text, recomputed token counts, and audit flags; it is **not approved for training** and does not resolve questionable clinical labels.

## Safe candidate training

The Random Forest and XGBoost training scripts now require a source dataset with `patient_id`, `split`, and `disease` columns. The `split` values must be exactly `train`, `validation`, and `test`; patient IDs may not cross splits; and all labels must exist in each split. The current CSV intentionally fails this preflight.

When an appropriately licensed patient-level dataset and splits are available, run from `backend`:

```powershell
.\venv\Scripts\python.exe -m app.ml.symptom.train_random_forest
.\venv\Scripts\python.exe -m app.ml.symptom.train_xgboost
```

These scripts fit only the training partition and write uniquely named candidate files under `backend/app/ml/symptom/artifacts/candidates/`. Candidate metadata records a dataset SHA-256, configuration, split sizes, and `not_evaluated_do_not_deploy`. They never overwrite the existing inference artifacts. A separate, validated evaluation and approval process is still required; candidates must not be copied into the production artifact paths until they pass it.

The current Random Forest evaluation JSON is a limited historical diagnostic, not an independent clinical test report. It excludes 581 singleton-class rows, tests on only 13 examples, does not have patient groups, and does not evaluate XGBoost or the ensemble. See `ML_ACCURACY_AUDIT.md`.

## Candidate additional dataset

DDXPlus is a potential research benchmark, not a drop-in replacement. The original project describes a CC-BY dataset of synthetic patients generated from a proprietary medical knowledge base and commercial rule-based system, with separate train/validation/test files and differential-diagnosis labels. It has a different evidence representation and disease taxonomy from this project, and synthetic performance would not establish real-world clinical validity.

- [DDXPlus project and data documentation](https://github.com/mila-iqia/ddxplus)
- [English DDXPlus release on Figshare](https://figshare.com/articles/dataset/DDXPlus_Dataset_English_/22687585)
- [DDXPlus paper](https://arxiv.org/abs/2205.09148)

The data has not been downloaded or added to this project. Verify attribution, license compatibility, class mapping, and evaluation scope before adopting it.

## X-ray model

No X-ray checkpoint or dataset is supplied. Do not claim X-ray inference is available until a licensed dataset, patient-level split, trained checkpoint, and independent evaluation report are supplied. DenseNet training and evaluation scripts do not substitute for those artifacts.
