# Random Forest Priority Evaluation

## Data source

This evaluation uses the project's fixed, clearly fictional `database/mock_data/*.json` sample. It uses 300 synthetic civic reports. These are academic sample records, not real Chandragiri Municipal reports, and the metrics must not be presented as real-world accuracy.

## Training setup

- Target: officer priority label (`LOW`, `MEDIUM`, `HIGH`)
- Training/test split: 80% training / 20% testing
- Split: stratified, `random_state=42`
- Model: `RandomForestClassifier`, 200 trees, balanced classes, `random_state=42`
- Features: category severity, supporter count, sensitive-place flag, category ID, ward ID, reopen count, danger/accident/flood keyword flags, report hour and report month
- Model file: `backend/app/analytics/priority_model.joblib`
- Training command:

```powershell
cd backend
.\.venv\Scripts\python.exe app\analytics\train_priority.py
```

The model file is generated locally and is intentionally ignored by Git.

## Measured results

The 300 synthetic rows were split into 240 training rows and 60 test rows.

| Metric | LOW | MEDIUM | HIGH |
|---|---:|---:|---:|
| Precision | 0.6190 | 1.0000 | 0.9474 |
| Recall | 1.0000 | 0.7407 | 0.9000 |
| F1 | 0.7647 | 0.8511 | 0.9231 |
| Support | 13 | 27 | 20 |

- Accuracy: **0.8500**
- Weighted F1: **0.8564**
- Macro average precision: **0.8555**
- Macro average recall: **0.8802**
- Macro average F1: **0.8463**

## Confusion matrix

Labels are ordered `LOW`, `MEDIUM`, `HIGH`.

| Actual \ Predicted | LOW | MEDIUM | HIGH |
|---|---:|---:|---:|
| LOW | 13 | 0 | 0 |
| MEDIUM | 6 | 20 | 1 |
| HIGH | 2 | 0 | 18 |

## Interpretation

The synthetic test set is too small and label-balancedness may not reflect real municipal operations. HIGH recall is 0.90, but this result is not evidence that the model is safe for automatic decisions. The rule strategy remains the fallback. Officers retain final authority and can override the predicted priority.
