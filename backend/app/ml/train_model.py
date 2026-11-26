import os
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, classification_report
import joblib

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATASETS_DIR = os.path.join(BASE_DIR, "datasets")
TRAINED_MODELS_DIR = os.path.join(BASE_DIR, "trained_models")

os.makedirs(DATASETS_DIR, exist_ok=True)
os.makedirs(TRAINED_MODELS_DIR, exist_ok=True)

DATASET_PATH = os.path.join(DATASETS_DIR, "flood_data.csv")
MODEL_PATH = os.path.join(TRAINED_MODELS_DIR, "flood_model.joblib")
SCALER_PATH = os.path.join(TRAINED_MODELS_DIR, "scaler.joblib")


def generate_synthetic_data(num_samples: int = 3000, random_state: int = 42) -> pd.DataFrame:
    """Generate realistic synthetic flood environmental data for ML training."""
    np.random.seed(random_state)

    # Features:
    # rainfall (mm): 0 to 180
    rainfall = np.random.exponential(scale=25, size=num_samples)
    rainfall = np.clip(rainfall, 0, 180)

    # water_level (meters above normal): 0.5 to 8.5
    water_level = np.random.normal(loc=2.5, scale=1.2, size=num_samples)
    water_level = np.clip(water_level, 0.2, 9.0)

    # humidity (%): 30 to 100
    humidity = np.random.normal(loc=70, scale=15, size=num_samples)
    humidity = np.clip(humidity, 30, 100)

    # temperature (°C): 15 to 42
    temperature = np.random.normal(loc=28, scale=5, size=num_samples)
    temperature = np.clip(temperature, 15, 42)

    # wind_speed (km/h): 2 to 65
    wind_speed = np.random.gamma(shape=3.0, scale=4.0, size=num_samples)
    wind_speed = np.clip(wind_speed, 2, 70)

    # previous_flood (0 or 1)
    previous_flood = np.random.choice([0, 1], size=num_samples, p=[0.75, 0.25])

    # True flood risk formula with non-linear relationships and noise
    risk_score = (
        0.35 * (rainfall / 100.0)
        + 0.35 * (water_level / 5.0)
        + 0.12 * (humidity / 100.0)
        + 0.08 * (wind_speed / 40.0)
        + 0.10 * previous_flood
        + np.random.normal(0, 0.08, num_samples)
    )

    # Threshold for flood occurrence
    flood_occurred = (risk_score >= 0.50).astype(int)

    df = pd.DataFrame({
        "rainfall": np.round(rainfall, 2),
        "water_level": np.round(water_level, 2),
        "humidity": np.round(humidity, 1),
        "temperature": np.round(temperature, 1),
        "wind_speed": np.round(wind_speed, 1),
        "previous_flood": previous_flood,
        "flood_occurred": flood_occurred
    })

    return df


def train_flood_model():
    """Train Random Forest classifier on dataset, evaluate and save model + scaler."""
    print("==================================================")
    print("FloodGuard AI - Random Forest Flood Model Training")
    print("==================================================")

    if os.path.exists(DATASET_PATH):
        print(f"Loading existing dataset from {DATASET_PATH}...")
        df = pd.read_csv(DATASET_PATH)
    else:
        print("Generating synthetic dataset (3000 samples)...")
        df = generate_synthetic_data(num_samples=3000)
        df.to_csv(DATASET_PATH, index=False)
        print(f"Saved dataset to {DATASET_PATH}")

    # Check missing values
    print("Checking missing values:")
    print(df.isnull().sum())
    df = df.dropna()

    feature_cols = ["rainfall", "water_level", "humidity", "temperature", "wind_speed", "previous_flood"]
    X = df[feature_cols]
    y = df["flood_occurred"]

    print(f"\nClass balance in dataset:")
    print(y.value_counts(normalize=True).round(3))

    # Train / Test split (80 / 20)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )

    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Train Random Forest Classifier
    print("\nTraining Random Forest Classifier (n_estimators=150, max_depth=12)...")
    clf = RandomForestClassifier(
        n_estimators=150,
        max_depth=12,
        min_samples_split=4,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )
    clf.fit(X_train_scaled, y_train)

    # Evaluate
    y_pred = clf.predict(X_test_scaled)
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    cm = confusion_matrix(y_test, y_pred)

    print("\nModel Evaluation Results on Test Set (20%):")
    print(f"  Accuracy:  {acc:.4f} ({acc*100:.2f}%)")
    print(f"  Precision: {prec:.4f}")
    print(f"  Recall:    {rec:.4f}")
    print(f"  F1-Score:  {f1:.4f}")
    print("\nConfusion Matrix:")
    print(cm)
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=["No Flood", "Flood"]))

    # Feature Importance
    importances = clf.feature_importances_
    print("Feature Importances:")
    for col, imp in sorted(zip(feature_cols, importances), key=lambda x: x[1], reverse=True):
        print(f"  - {col}: {imp:.4f}")

    # Save artifacts
    joblib.dump(clf, MODEL_PATH)
    joblib.dump(scaler, SCALER_PATH)
    print(f"\nModel saved successfully to:  {MODEL_PATH}")
    print(f"Scaler saved successfully to: {SCALER_PATH}")
    print("==================================================")

    return {
        "accuracy": acc,
        "precision": prec,
        "recall": rec,
        "f1": f1,
        "confusion_matrix": cm.tolist()
    }


if __name__ == "__main__":
    train_flood_model()
