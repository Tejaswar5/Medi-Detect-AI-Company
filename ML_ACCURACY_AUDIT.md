# MediDetect AI: Symptom-Model Accuracy Audit

Audit scope: the checked-in symptom dataset and training/evaluation code, locally available model artifacts, inference/API flow, and the React result display. No model was retrained, no production artifact was overwritten, and the original CSV was not changed.

## A. Why the pneumonia score is low

The model has to distribute scores across **611 disease labels**, but the source has only **644 disease-profile rows**. `Bacterial Pneumonia` appears once. 581 of the 611 labels appear exactly once, and there are no patient or encounter records from which to estimate how symptoms vary within a disease.

For the sole Bacterial Pneumonia row in the CSV (`high fever`, `productive cough`, `chest pain`, `shortness of breath`, `chills`, `confusion`), the currently installed artifacts return:

| Model | Score for Bacterial Pneumonia | Model's top label |
|---|---:|---|
| Random Forest | 0.032883 (3.288%) | Bacterial Pneumonia |
| XGBoost | 0.001510 (0.151%) | Myasthenia Gravis |
| 50/50 ensemble | 0.017197 (1.720%) | Bacterial Pneumonia |

This is a diagnostic reproduction on the dataset's disease profile, **not the user's actual input**. It shows model disagreement: XGBoost assigns the target a very small score, which lowers the arithmetic-mean ensemble. There are also five other pneumonia-named labels in the CSV, including generic, viral, severe, and COVID-19 pneumonia profiles.

The reported **1.42% cannot be reproduced exactly** without the exact submitted symptom strings and the exact artifact versions used for that request. It is not scientifically justified to claim that class imbalance alone caused that exact value. The evidence supports a broader cause: extremely sparse disease profiles, 611-way class competition, and disagreeing uncalibrated models. The normalized scores are not calibrated clinical likelihoods.

## B. Dataset quality

Audited file: `backend/data/disease_information.csv`  
SHA-256: `1aa02ebea853797c1ed6494700335722d7e7c313a72bc384bf08c8a0d88818ae`

| Check | Result |
|---|---:|
| Rows / columns | 644 / 7 |
| Unique disease IDs / labels | 644 / 611 |
| Unique normalized symptom terms | 1,399 |
| Missing values | 0 in all 7 columns |
| Exact duplicate rows | 0 |
| Empty symptom lists | 0 |
| Rows in singleton disease classes | 581 |
| Labels with 2 records | 27 |
| Labels with 3 records | 3 |
| Labels with 4 or more records | 0 |
| Declared `symptom_count` mismatches | 4 |

Additional issues:

- Two Urticaria rows have the same normalized disease/symptom profile but different organ metadata (`Immune System` versus `Skin`).
- Three exact symptom vectors are assigned to two different disease labels each: Tuberculosis/Pulmonary Tuberculosis, Rheumatoid Arthritis/Early Rheumatoid Arthritis, and Perforated Ulcer/Intestinal Perforation. These may represent overlapping or hierarchical diagnoses; a clinical reviewer must resolve them.
- The `NORMAL` row declares zero symptoms but contains the text `No symptoms`; the current feature pipeline treats that text as a symptom token. This semantic ambiguity is flagged, not silently rewritten.
- `COVID19`, `PNEUMONIA`, and `TURBERCULOSIS` have count mismatches; the latter also appears to need label review. Labels were not auto-corrected.
- `General Blood Test` appears in 640/644 `recommended_tests` cells. The CSV contains no sources or review metadata for these test suggestions.
- The file has no patient/encounter identifiers, dataset citation, source, or license metadata. It is a disease-profile lookup table, not a patient-level clinical cohort.

The detailed, reproducible report is `backend/reports/symptom_dataset_quality_report.json`. A separate mechanical review copy is `backend/reports/disease_information_cleaned.csv`; it retains every original row and column, adds normalized symptom strings, recomputed token counts, and audit flags. It is **not approved for model training**. The original source file remains unchanged.

## C. Existing training and artifact provenance

The original Random Forest and XGBoost scripts trained on the full CSV, built the vocabulary from all rows, and wrote directly to the live artifact filenames. There was no held-out test set in those training scripts. Current artifacts contain only `model`, `label_encoder`, and `vocabulary`; no source hash, training timestamp, model version, or evaluation metadata is embedded.

The installed artifacts load and match the current 1,399-feature vocabulary and 611-label ordering:

| Artifact | SHA-256 | Configuration observed |
|---|---|---|
| `random_forest_symptom.joblib` | `38f2974cceec2589ba0c0d1db3a34fe3e8f956f9f9c7051c26b9393378b81f80` | 100 trees, depth 20, minimum leaf 2, balanced class weights |
| `xgboost_symptom.joblib` | `851a9ebc78e8d75bb9832da4a131b87cb946a3004d0a7c214e8bca574872edc6` | 80 rounds, depth 4, learning rate 0.05, subsample/column sample 0.8 |

These hashes identify the local files, but the missing artifact metadata means they cannot prove their exact source CSV or training date. The RF's embedded tree sample weights are consistent with fitting 644 rows; the historical training script also fits all rows. No production model was retrained or replaced during this audit.

## D. Training safeguards added

- Both training commands now require explicit `patient_id` and `split` columns with `train`, `validation`, and `test` partitions.
- They reject patients crossing partitions and require every disease label in each partition.
- They fit the vocabulary, encoder, and model on the training partition only.
- They write uniquely named, metadata-bearing candidates under `backend/app/ml/symptom/artifacts/candidates/`, never to the live inference paths.
- Candidate metadata explicitly says `not_evaluated_do_not_deploy`.

The current data fails this preflight because it has neither patient IDs nor split assignments. Training was deliberately not run.

## E. Existing evaluation and model comparisons

The existing historical evaluator excludes the 581 singleton-class rows, builds a 177-feature vocabulary before the split, and evaluates one Random Forest on a 50-row train / 13-row test split. Its recorded values are:

| Metric | Historical diagnostic |
|---|---:|
| Accuracy | 0.6923 |
| Macro precision / recall / F1 | 0.5667 / 0.6000 / 0.5778 |
| Weighted precision / recall / F1 | 0.6538 / 0.6923 / 0.6667 |

These are **not independent patient-level test results** and are not clinically meaningful evidence: the dataset has no patient IDs, 581 rows were excluded, and only 13 examples were tested. They must not be used to claim real-world accuracy.

No valid, comparable held-out results are available for XGBoost, the ensemble, Extra Trees, gradient boosting, or logistic regression. Top-3/top-5 accuracy, reliable per-disease performance, confidence intervals, Brier score, expected calibration error, and calibration curves have not been established. Training or calibration on the current rows would create false assurance, so those comparisons were not fabricated or run.

## F. Prediction and frontend changes

- The API now returns up to five ranked candidates plus matched and unrecognized symptoms.
- The UI labels values as **uncalibrated ranking scores**, not percentages or clinical confidence; it shows alternatives and symptom matching.
- It warns that the model is not clinically validated and that a low score cannot rule out a serious condition.
- The frontend no longer presents the unsupported CSV test recommendation.
- Unknown-only inputs remain rejected; partially unknown inputs are disclosed in the response.
- Exact symptom matching remains conservative. No synonym, stemming, or medical-spelling rules were invented without clinical review.
- The form and result now show emergency guidance independently of model score, based on [NHS chest-pain guidance](https://www.nhs.uk/symptoms/chest-pain/) and [NHS shortness-of-breath guidance](https://www.nhs.uk/symptoms/shortness-of-breath/). This is general safety information, not an automated emergency triage classifier.

## G. Additional dataset candidate

DDXPlus is a research candidate, not an automatic fix. Its authors describe a CC-BY English release with about 1.29 million **synthetic** patients, explicit train/validation/test files, and different binary/categorical/multi-choice evidence and differential-diagnosis representation. The authors state that it was generated using a proprietary medical knowledge base and commercial rule-based system. It may support engineering experiments, but it does not establish real-world clinical validity and does not map directly to this project's 611 labels.

- [Official DDXPlus repository and dataset documentation](https://github.com/mila-iqia/ddxplus)
- [English DDXPlus release on Figshare](https://figshare.com/articles/dataset/DDXPlus_Dataset_English_/22687585)
- [DDXPlus paper](https://arxiv.org/abs/2205.09148)

No external dataset was downloaded or added.

## H. Remaining blockers and commands

Blocked pending a licensed, source-documented patient/encounter dataset, clinical label review, clinician-reviewed symptom mapping, and independent test protocol:

- scientifically defensible model comparison and hyperparameter tuning;
- calibration and confidence categories;
- per-disease metrics and confidence intervals;
- evidence-backed disease-specific recommendations and investigations;
- emergency-warning rules reviewed by qualified clinicians;
- claims of clinical accuracy or production readiness.

Run the local audit and configured tests:

```powershell
cd backend
.\venv\Scripts\python.exe -m app.ml.symptom.audit_dataset
.\venv\Scripts\python.exe -m pytest -vv -ra
```

The training commands intentionally fail on the current CSV until appropriate patient-grouped splits are supplied. Do not copy candidate files into the live artifact paths without a separately reviewed evaluation.
