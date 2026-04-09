"""
SALARY PREDICTION MODEL TRAINING
This script downloads the Kaggle Data Science Job Salaries dataset, trains an XGBoost model, and saves it.
Think of it as "teaching" the computer to predict salaries based on real job data.
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import OrdinalEncoder, StandardScaler, LabelEncoder
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
import joblib
import os
import kagglehub
from xgboost import XGBRegressor

print("=" * 50)
print("🤖 SALARY PREDICTION MODEL TRAINING")
print("=" * 50)

# STEP 1: DOWNLOAD REAL DATASET
print("\n📊 Step 1: Downloading Kaggle dataset...")

# Download latest version
path = kagglehub.dataset_download("ruchi798/data-science-job-salaries")
csv_path = os.path.join(path, "ds_salaries.csv")

print(f"Dataset downloaded to: {csv_path}")

# Load the data
df = pd.read_csv(csv_path)
print(f"✅ Loaded dataset with {len(df)} rows and {len(df.columns)} columns")
print(f"Columns: {list(df.columns)}")

# STEP 2: EXPLORE AND PREPARE DATA
print("\n🔧 Step 2: Exploring and preparing data...")

# Target variable
y = df['salary_in_usd']
print(f"Salary range: ${y.min():,.0f} - ${y.max():,.0f}")
print(f"Average salary: ${y.mean():,.0f}")

# Features
# Ordinal features (can be encoded as numbers)
ordinal_features = ['experience_level', 'company_size']
ordinal_mappings = {
    'experience_level': {'EN': 0, 'MI': 1, 'SE': 2, 'EX': 3},
    'company_size': {'S': 0, 'M': 1, 'L': 2}
}

# Categorical features (will be label encoded)
categorical_features = ['employment_type', 'job_title', 'employee_residence', 'company_location']

# Numerical features
numerical_features = ['work_year', 'remote_ratio']

# Encode ordinal features
for col, mapping in ordinal_mappings.items():
    df[col + '_encoded'] = df[col].map(mapping)

# Prepare X
X = df[numerical_features + [col + '_encoded' for col in ordinal_features] + categorical_features]
print(f"Features: {list(X.columns)}")
print(f"Feature matrix shape: {X.shape}")

# STEP 3: CREATE PREPROCESSING PIPELINE
print("\n🏗️ Step 3: Building preprocessing pipeline...")

# Preprocessor for categorical features (label encoding)
preprocessor = ColumnTransformer([
    ('categorical', LabelEncoder(), categorical_features),  # This will be handled differently
    ('numerical', StandardScaler(), numerical_features + [col + '_encoded' for col in ordinal_features])
], remainder='passthrough')

# Actually, for XGBoost, we can use label encoding for categoricals
# Let's encode categoricals
label_encoders = {}
for col in categorical_features:
    le = LabelEncoder()
    X[col] = le.fit_transform(X[col])
    label_encoders[col] = le

# Now X has all numerical features
print("✅ Data preprocessed successfully")

# STEP 4: TRAIN XGBOOST MODEL WITH HYPERPARAMETER TUNING
print("\n🎓 Step 4: Training XGBoost model with hyperparameter tuning...")

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Define parameter grid for tuning
param_grid = {
    'n_estimators': [100, 200, 300],
    'max_depth': [3, 5, 7],
    'learning_rate': [0.01, 0.1, 0.2],
    'subsample': [0.8, 0.9, 1.0]
}

# Create XGBoost model
xgb = XGBRegressor(random_state=42, objective='reg:squarederror')

# Grid search with cross-validation
grid_search = GridSearchCV(
    xgb, 
    param_grid, 
    cv=5, 
    scoring='r2', 
    n_jobs=-1, 
    verbose=1
)

print("Starting grid search...")
grid_search.fit(X_train, y_train)

# Best model
best_model = grid_search.best_estimator_
print(f"Best parameters: {grid_search.best_params_}")

# Evaluate
train_score = best_model.score(X_train, y_train)
test_score = best_model.score(X_test, y_test)

print(f"📊 Training R²: {train_score:.4f}")
print(f"📊 Testing R²: {test_score:.4f}")
print(f"⚠️  Difference: {train_score - test_score:.4f} {'(Overfitting)' if train_score - test_score > 0.1 else '(Good fit)'}")

# STEP 5: SAVE THE MODEL AND ENCODERS
print("\n💾 Step 5: Saving model and encoders...")

# Create models directory if it doesn't exist
os.makedirs('models', exist_ok=True)

# Save the model
model_path = 'models/salary_predictor_xgb.pkl'
joblib.dump(best_model, model_path)
print(f"✅ Model saved to: {model_path}")

# Save label encoders
encoders_path = 'models/label_encoders.pkl'
joblib.dump(label_encoders, encoders_path)
print(f"✅ Encoders saved to: {encoders_path}")

# STEP 6: TEST PREDICTIONS
print("\n🧪 Testing with sample predictions...")

# Sample data (similar to dataset)
sample_data = {
    'work_year': [2023, 2024],
    'remote_ratio': [100, 0],
    'experience_level_encoded': [2, 1],  # SE, MI
    'company_size_encoded': [1, 2],  # M, L
    'employment_type': ['FT', 'FT'],
    'job_title': ['Data Scientist', 'ML Engineer'],
    'employee_residence': ['US', 'US'],
    'company_location': ['US', 'US']
}

# Encode categoricals
for col in categorical_features:
    sample_data[col] = label_encoders[col].transform(sample_data[col])

sample_df = pd.DataFrame(sample_data)
predictions = best_model.predict(sample_df)

for i, pred in enumerate(predictions):
    print(f"Sample {i+1} prediction: ${pred:,.2f}")

print("\n" + "=" * 50)
print("✅ TRAINING COMPLETE! XGBoost model ready for API.")
print("=" * 50)