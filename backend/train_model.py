import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, r2_score

# Load training data
data = pd.read_csv("twincity_traffic_training.csv")

# Features and target
X = data.drop(columns=["traffic_volume"])
y = data["traffic_volume"]

# Feature types
categorical_features = ["weather_main"]

numeric_features = [
    "hour",
    "day_of_week",
    "month",
    "temp_c",
    "rain_1h",
    "snow_1h",
    "clouds_all",
    "is_holiday",
    "traffic_volume_lag_1h",
    "traffic_volume_lag_3h",
    "traffic_volume_lag_24h",
    "rolling_3h_mean"
]

# Preprocessing
preprocessor = ColumnTransformer(
    transformers=[
        ("weather", OneHotEncoder(handle_unknown="ignore"), categorical_features),
        ("numeric", "passthrough", numeric_features)
    ]
)

# AI model
model = Pipeline([
    ("preprocessor", preprocessor),
    ("regressor", RandomForestRegressor(
        n_estimators=150,
        max_depth=14,
        random_state=42,
        n_jobs=-1
    ))
])

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Train
print("Training TwinCity AI traffic model...")
model.fit(X_train, y_train)

# Evaluate
predictions = model.predict(X_test)

print("MAE:", round(mean_absolute_error(y_test, predictions), 2))
print("R2:", round(r2_score(y_test, predictions), 3))

# Save trained model
joblib.dump(model, "traffic_model.pkl")

print("SUCCESS: traffic_model.pkl created!")