# Data Science and Machine Learning

## Data preparation

- Inspect data types, missing values, duplicates, and outliers.
- Split data before fitting transformations to avoid leakage.
- Normalize or standardize features when scale affects the model.
- Encode categorical variables consistently.
- Keep a reproducible preprocessing pipeline.

## Learning types

- Supervised learning uses labeled examples.
- Classification predicts categories.
- Regression predicts continuous values.
- Unsupervised learning finds patterns without labels.
- Clustering groups similar observations.
- Dimensionality reduction compresses feature space.

## Evaluation

- Accuracy can be misleading on imbalanced classes.
- Precision measures correctness of positive predictions.
- Recall measures how many actual positives were found.
- F1 balances precision and recall.
- ROC-AUC evaluates ranking across thresholds.
- MAE and RMSE are common regression metrics.
- Cross-validation estimates generalization more reliably.

## Common problems

- Overfitting means strong training performance but weak generalization.
- Underfitting means the model is too simple or insufficiently trained.
- Data leakage exposes information unavailable at prediction time.
- Concept drift changes the data distribution after deployment.
- Class imbalance may require weighting, resampling, or threshold tuning.

## Interview signals

- A junior candidate should explain train/test splits and basic metrics.
- A mid-level candidate should identify leakage, imbalance, and overfitting.
- A senior candidate should discuss monitoring, drift, reproducibility, and deployment trade-offs.
