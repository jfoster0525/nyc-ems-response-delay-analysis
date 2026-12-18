
# Phase 6: Predictive Modeling
# NYC EMS Response Delay Project | January 2025 Dataset
# Build and evaluate models that predict whether EMS response times exceed 12 minutes

from pathlib import Path

import duckdb
import pandas as pd

from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

import matplotlib.pyplot as plt

# Prepare Training and Testing Data
# Load engineered features and arrange incidents chronologically before splitting the dataset

folder = Path(__file__).resolve().parent
con = duckdb.connect(str(folder / "ems_project.duckdb"), read_only=True)

df = con.execute("SELECT * FROM ems_features").df()
con.close()

# Exclude incidents without complete historical call data
df = df[df["incident_timestamp"] >= "2025-01-01 01:00:00"].copy()
df = df.sort_values("incident_timestamp").reset_index(drop=True)

# Select the variables used to predict response delays
feature_columns = [
    "BOROUGH",
    "INITIAL_SEVERITY_LEVEL_CODE",
    "INITIAL_CALL_TYPE",
    "hour_of_day",
    "day_of_week",
    "is_weekend",
    "time_of_day",
    "previous_hour_calls"
]

# Reserve the last 20% of incidents for testing
split_index = int(len(df) * 0.80)

train_df = df.iloc[:split_index]
test_df = df.iloc[split_index:]

X_train = train_df[feature_columns]
X_test = test_df[feature_columns]

y_train = train_df["delayed_12min"]
y_test = test_df["delayed_12min"]

# Check the training and testing datasets
print("Training Incidents:", len(X_train))
print("Testing Incidents:", len(X_test))

print("\nTraining Delay Rate (%):", round(y_train.mean() * 100, 2))
print("Testing Delay Rate (%):", round(y_test.mean() * 100, 2))

print("\nTraining Date Range:")
print(train_df["incident_timestamp"].min(), "to", train_df["incident_timestamp"].max())

print("\nTesting Date Range:")
print(test_df["incident_timestamp"].min(), "to", test_df["incident_timestamp"].max())
# Findings:
# The modeling dataset was divided chronologically into 102,627 training incidents and 25,657 testing incidents
# Training data covers January 1–25, while later incidents from January 25–31 were reserved for testing
# Delay rates were similar across both datasets (36.89% training vs 37.69% testing), suggesting little change in the overall class distribution
# A model predicting every incident as non-delayed would achieve approximately 62.31% testing accuracy
# This chronological split allows us to evaluate whether the relationships identified in Phases 3 and 5 generalize to later incidents


# Logistic Regression Model
# Train a classification model to predict whether an EMS response will exceed 12 minutes

# Separate categorical and numerical predictors
categorical_features = [
    "BOROUGH",
    "INITIAL_SEVERITY_LEVEL_CODE",
    "INITIAL_CALL_TYPE",
    "time_of_day"
]

numerical_features = [
    "hour_of_day",
    "day_of_week",
    "is_weekend",
    "previous_hour_calls"
]

# Convert categorical variables into numbers and standardize numerical variables
preprocessing = ColumnTransformer([
    ("categorical", OneHotEncoder(handle_unknown="ignore"), categorical_features),
    ("numerical", StandardScaler(), numerical_features)
])

# Build the logistic regression model
model = Pipeline([
    ("preprocessing", preprocessing),
    ("logistic_regression", LogisticRegression(max_iter=1000))
])

# Train the model using earlier EMS incidents
model.fit(X_train, y_train)

# Predict delays for the testing incidents
predictions = model.predict(X_test)

# Evaluate the model's performance
print("\nLogistic Regression Results:")
print("Accuracy:", round(accuracy_score(y_test, predictions), 3))
print("Precision:", round(precision_score(y_test, predictions), 3))
print("Recall:", round(recall_score(y_test, predictions), 3))
print("F1 Score:", round(f1_score(y_test, predictions), 3))

# Calculate the accuracy of always predicting the most common training category
majority_class = y_train.mode()[0]
baseline_accuracy = (y_test == majority_class).mean()

print("\nBaseline Accuracy:", round(baseline_accuracy, 3))
# Findings:
# The first logistic regression model achieved 74.4% accuracy on the chronological testing dataset
# This exceeds the majority-class baseline of 62.31% by approximately 12.1 percentage points
# The model achieved 68.2% precision and 60.3% recall when identifying incidents exceeding the 12-minute threshold
# Although the model performs better than the baseline, it still fails to identify approximately 39.7% of delayed incidents
# Phases 3 and 5 identified relationships involving borough, severity, time of day, and call volume that motivated the selected predictors
# These initial results suggest the combined features provide predictive information, although individual feature contributions remain untested
# Further evaluation is needed to understand prediction errors and improve the model's ability to identify delays


# Confusion Matrix Analysis
# Examine how often the model correctly and incorrectly predicts delayed incidents

# Compare actual incident outcomes with the model's predictions
matrix = confusion_matrix(y_test, predictions, labels=[0, 1])

true_negative, false_positive, false_negative, true_positive = matrix.ravel()

print("\nLogistic Regression Confusion Matrix:")
print(matrix)

print("\nPrediction Breakdown:")
print("True Negatives:", true_negative)
print("False Positives:", false_positive)
print("False Negatives:", false_negative)
print("True Positives:", true_positive)

# Calculate the percentage of delayed incidents missed by the model
missed_delay_rate = false_negative / (false_negative + true_positive) * 100

print("\nMissed Delay Rate (%):", round(missed_delay_rate, 2))
# Findings:
# The logistic regression model correctly classified 19,099 of 25,657 testing incidents
# The confusion matrix identified 13,265 true negatives, 5,834 true positives, 2,721 false positives, and 3,837 false negatives
# Of the 9,671 actual delayed incidents, the model failed to identify 39.68%
# False negatives exceeded false positives, highlighting the model's difficulty identifying certain delayed responses
# Improving recall could help identify more delays, although this may increase the number of false alarms
# Comparing these results against a Random Forest model will help determine whether a different approach improves classification performance


# Random Forest Classification
# Compare a tree-based model against the initial logistic regression results

# Build a Random Forest model using the same predictors
random_forest = Pipeline([
    ("preprocessing", preprocessing),
    ("random_forest", RandomForestClassifier(
        n_estimators=100,
        max_depth=12,
        min_samples_leaf=10,
        random_state=42,
        n_jobs=-1
    ))
])

# Train using the same training incidents
random_forest.fit(X_train, y_train)

# Predict response delays for the same testing incidents
forest_predictions = random_forest.predict(X_test)

print("\nRandom Forest Results:")
print("Accuracy:", round(accuracy_score(y_test, forest_predictions), 3))
print("Precision:", round(precision_score(y_test, forest_predictions), 3))
print("Recall:", round(recall_score(y_test, forest_predictions), 3))
print("F1 Score:", round(f1_score(y_test, forest_predictions), 3))

# Compare the two classification models
print("\nLogistic Regression vs Random Forest:")
print("Logistic Regression Accuracy:", round(accuracy_score(y_test, predictions), 3))
print("Random Forest Accuracy:", round(accuracy_score(y_test, forest_predictions), 3))
# Findings:
# Random Forest achieved 74.9% accuracy and 70.0% precision, slightly outperforming Logistic Regression on both metrics
# However, its recall decreased to 58.6%, compared with 60.3% for Logistic Regression
# The F1 scores were nearly identical (0.638 vs 0.640), indicating similar overall precision-recall performance
# Random Forest's additional complexity did not produce a substantial improvement in classification performance
# Logistic Regression remains a strong candidate because of its slightly higher recall and simpler interpretation


# Compare Model Prediction Errors
# Examine how many delayed incidents each classification model fails to identify

forest_matrix = confusion_matrix(y_test, forest_predictions, labels=[0, 1])

print("\nRandom Forest Confusion Matrix:")
print(forest_matrix)

# Compare false negatives and false positives
logistic_matrix = confusion_matrix(y_test, predictions, labels=[0, 1])

print("\nModel Error Comparison:")
print("Logistic Regression False Negatives:", logistic_matrix[1, 0])
print("Random Forest False Negatives:", forest_matrix[1, 0])

print("Logistic Regression False Positives:", logistic_matrix[0, 1])
print("Random Forest False Positives:", forest_matrix[0, 1])
# Findings:
# Random Forest made 121 more correct predictions overall than Logistic Regression
# It reduced false positives from 2,721 to 2,431 but increased false negatives from 3,837 to 4,006
# This reveals a trade-off between avoiding false alarms and correctly identifying delayed responses
# Logistic Regression may be preferable when identifying more delayed incidents is the main priority
# Neither model showed a decisive overall advantage, suggesting that model selection should depend on the project's objectives


# 6. Classification Threshold Analysis
# Examine how changing the probability threshold affects precision and recall

# Reserve the final 20% of training incidents for validation
validation_split = int(len(X_train) * 0.80)

X_subtrain = X_train.iloc[:validation_split]
y_subtrain = y_train.iloc[:validation_split]

X_validation = X_train.iloc[validation_split:]
y_validation = y_train.iloc[validation_split:]

# Train a separate logistic regression model without using validation or test data
validation_model = clone(model)
validation_model.fit(X_subtrain, y_subtrain)

# Calculate predicted probabilities of delayed responses
delay_probabilities = validation_model.predict_proba(X_validation)[:, 1]

print("\nClassification Threshold Comparison:")

for threshold in [0.30, 0.40, 0.50, 0.60]:
    threshold_predictions = (delay_probabilities >= threshold).astype(int)

    precision = precision_score(y_validation, threshold_predictions)
    recall = recall_score(y_validation, threshold_predictions)
    f1 = f1_score(y_validation, threshold_predictions)

    print(f"\nThreshold: {threshold}")
    print("Precision:", round(precision, 3))
    print("Recall:", round(recall, 3))
    print("F1 Score:", round(f1, 3))
# Findings:
# Lowering the classification threshold increased recall but reduced precision, revealing a trade-off between detecting delays and producing false alarms
# At the default threshold of 0.50, the validation model achieved 63.8% recall and 64.9% precision
# Reducing the threshold to 0.40 increased recall to 75.9% while decreasing precision to 59.2%
# The 0.40 threshold achieved the highest F1 score (0.665) among the four thresholds tested
# Based on these validation results, 0.40 was selected for final evaluation on the testing dataset


# Final Logistic Regression Evaluation
# Apply the selected validation threshold to the held-out testing dataset

selected_threshold = 0.40

# Get delay probabilities from the model trained on the full training dataset
test_probabilities = model.predict_proba(X_test)[:, 1]

# Classify incidents using the selected threshold
final_predictions = (test_probabilities >= selected_threshold).astype(int)

print("\nFinal Logistic Regression Results:")
print("Threshold:", selected_threshold)
print("Accuracy:", round(accuracy_score(y_test, final_predictions), 3))
print("Precision:", round(precision_score(y_test, final_predictions), 3))
print("Recall:", round(recall_score(y_test, final_predictions), 3))
print("F1 Score:", round(f1_score(y_test, final_predictions), 3))

# Examine prediction errors at the selected threshold
final_matrix = confusion_matrix(y_test, final_predictions, labels=[0, 1])

print("\nFinal Confusion Matrix:")
print(final_matrix)

print("\nMissed Delayed Incidents:", final_matrix[1, 0])
print("False Delay Warnings:", final_matrix[0, 1])
# Findings:
# Lowering the classification threshold to 0.40 improved testing recall from 60.3% to 73.3%
# The model correctly identified 1,251 additional delayed incidents, reducing false negatives from 3,837 to 2,586
# This improvement came at the cost of 1,618 additional false positives and a decrease in accuracy from 74.4% to 73.0%
# The final F1 score increased from 0.640 to 0.672, indicating a better balance of precision and recall
# Logistic Regression with a 0.40 threshold was selected as the final candidate because identifying delayed responses was prioritized
# Further testing on additional months would be necessary to evaluate its reliability beyond January 2025



# Save Model Performance Results
# Store evaluation metrics for visualization without retraining the models
results_folder = folder / "results"
results_folder.mkdir(exist_ok=True)

model_metrics = pd.DataFrame({
    "Metric": ["Accuracy", "Precision", "Recall", "F1 Score"],
    "Threshold 0.50": [
        accuracy_score(y_test, predictions),
        precision_score(y_test, predictions),
        recall_score(y_test, predictions),
        f1_score(y_test, predictions)
    ],
    "Threshold 0.40": [
        accuracy_score(y_test, final_predictions),
        precision_score(y_test, final_predictions),
        recall_score(y_test, final_predictions),
        f1_score(y_test, final_predictions)
    ]
})

model_metrics.to_csv(results_folder / "model_performance_metrics.csv", index=False)

print("\nModel performance results saved successfully")
