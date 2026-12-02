# ============================================================
# TwinCity AI - Traffic Prediction Model Training
# ============================================================

from pathlib import Path
import sys

import pandas as pd
import joblib

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score


# ============================================================
# PATHS
# ============================================================

# train_model.py is inside backend/ml/
ML_DIR = Path(__file__).resolve().parent

# CSV is inside backend/data/
DATA_PATH = ML_DIR.parent / "data" / "traffic_history.csv"

# Saved model goes inside backend/ml/
MODEL_PATH = ML_DIR / "traffic_model.pkl"


# ============================================================
# REQUIRED DATA
# ============================================================

REQUIRED_COLUMNS = [
    "timestamp",
    "zone",
    "traffic_density",
    "vehicle_count",
    "average_speed",
    "weather",
    "incident_count",
]


# ============================================================
# TRAINING FUNCTION
# ============================================================

def train_model():

    print("=" * 50)
    print("TwinCity AI - Traffic Prediction Training")
    print("=" * 50)

    print(f"\nCSV location: {DATA_PATH}")

    # --------------------------------------------------------
    # Check if dataset exists
    # --------------------------------------------------------

    if not DATA_PATH.exists():

        print("\nTRAINING FAILED")
        print("CSV file not found!")
        print(f"\nExpected location:\n{DATA_PATH}")

        print("\nCreate the following folder if it does not exist:")
        print(ML_DIR.parent / "data")

        print("\nThen place traffic_history.csv inside that folder.")

        return

    # --------------------------------------------------------
    # Load dataset
    # --------------------------------------------------------

    try:

        df = pd.read_csv(DATA_PATH)

    except pd.errors.EmptyDataError:

        print("\nTRAINING FAILED")
        print("Your CSV file is empty.")

        print("\nAdd the traffic dataset into:")
        print(DATA_PATH)

        return

    except Exception as e:

        print("\nCould not read CSV file.")
        print(f"Error: {e}")

        return

    # --------------------------------------------------------
    # Check empty dataset
    # --------------------------------------------------------

    if df.empty:

        print("\nTRAINING FAILED")
        print("The CSV contains no data rows.")

        return

    # --------------------------------------------------------
    # Clean column names
    # --------------------------------------------------------

    df.columns = df.columns.str.strip()

    # --------------------------------------------------------
    # Validate columns
    # --------------------------------------------------------

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:

        print("\nTRAINING FAILED")
        print("Missing required CSV columns:")

        for column in missing_columns:
            print(f"- {column}")

        print("\nRequired columns:")

        print(", ".join(REQUIRED_COLUMNS))

        return

    # --------------------------------------------------------
    # Clean dataset
    # --------------------------------------------------------

    df = df.dropna(subset=REQUIRED_COLUMNS).copy()

    if df.empty:

        print("\nTRAINING FAILED")
        print("No valid rows remaining after cleaning.")

        return

    # --------------------------------------------------------
    # Convert data types
    # --------------------------------------------------------

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        errors="coerce"
    )

    numeric_columns = [
        "traffic_density",
        "vehicle_count",
        "average_speed",
        "incident_count",
    ]

    for column in numeric_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    df = df.dropna(
        subset=["timestamp"] + numeric_columns
    )

    if len(df) < 5:

        print("\nTRAINING FAILED")
        print("Not enough valid records to train.")

        print(f"Valid records found: {len(df)}")
        print("Please add more traffic data.")

        return

    # --------------------------------------------------------
    # Feature engineering
    # --------------------------------------------------------

    df["hour"] = df["timestamp"].dt.hour

    df["day"] = df["timestamp"].dt.day

    df["day_of_week"] = df["timestamp"].dt.dayofweek

    df["month"] = df["timestamp"].dt.month

    df["is_weekend"] = (
        df["timestamp"].dt.dayofweek >= 5
    ).astype(int)

    # --------------------------------------------------------
    # Features and target
    # --------------------------------------------------------

    FEATURES = [
        "zone",
        "weather",
        "vehicle_count",
        "average_speed",
        "incident_count",
        "hour",
        "day",
        "day_of_week",
        "month",
        "is_weekend",
    ]

    TARGET = "traffic_density"

    X = df[FEATURES]

    y = df[TARGET]

    # --------------------------------------------------------
    # Categorical features
    # --------------------------------------------------------

    categorical_features = [
        "zone",
        "weather",
    ]

    numerical_features = [
        "vehicle_count",
        "average_speed",
        "incident_count",
        "hour",
        "day",
        "day_of_week",
        "month",
        "is_weekend",
    ]

    # --------------------------------------------------------
    # Preprocessing
    # --------------------------------------------------------

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                categorical_features,
            ),
            (
                "numerical",
                "passthrough",
                numerical_features,
            ),
        ]
    )

    # --------------------------------------------------------
    # Random Forest model
    # --------------------------------------------------------

    model = RandomForestRegressor(
        n_estimators=200,
        max_depth=10,
        min_samples_split=2,
        random_state=42,
    )

    # --------------------------------------------------------
    # Full ML pipeline
    # --------------------------------------------------------

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", model),
        ]
    )

    # --------------------------------------------------------
    # Split dataset
    # --------------------------------------------------------

    test_size = 0.2

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=42,
    )

    print("\nDataset loaded successfully")
    print(f"Total records: {len(df)}")
    print(f"Training records: {len(X_train)}")
    print(f"Testing records: {len(X_test)}")

    # --------------------------------------------------------
    # Train
    # --------------------------------------------------------

    print("\nTraining Random Forest model...")

    pipeline.fit(X_train, y_train)

    print("Training completed!")

    # --------------------------------------------------------
    # Evaluate
    # --------------------------------------------------------

    predictions = pipeline.predict(X_test)

    mae = mean_absolute_error(
        y_test,
        predictions
    )

    print("\nMODEL EVALUATION")
    print("-" * 30)

    print(f"Mean Absolute Error: {mae:.2f}")

    if len(y_test) > 1:

        r2 = r2_score(
            y_test,
            predictions
        )

        print(f"R2 Score: {r2:.3f}")

    # --------------------------------------------------------
    # Save model
    # --------------------------------------------------------

    joblib.dump(
        pipeline,
        MODEL_PATH
    )

    print("\nMODEL SAVED SUCCESSFULLY")
    print("-" * 30)

    print(f"Model location:\n{MODEL_PATH}")

    print("\nTwinCity AI traffic prediction model is ready!")

    print("=" * 50)


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":

    train_model()