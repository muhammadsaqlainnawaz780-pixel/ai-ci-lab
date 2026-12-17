# Model Comparison Before and After New Features

| Model | Feature Set | Precision | Recall | False Alarm Rate |
| --- | --- | --- | --- | --- |
| Logistic Regression | Before (3 feat) | 0.652 | 0.508 | 0.176 |
| Logistic Regression | After (5 feat) | 0.652 | 0.508 | 0.176 |
| Random Forest | Before (3 feat) | 0.620 | 0.525 | 0.209 |
| Random Forest | After (5 feat) | 0.569 | 0.492 | 0.242 |

Selected Logistic Regression for ml/model.joblib for the best balance of precision, recall, and false alarm rate.
