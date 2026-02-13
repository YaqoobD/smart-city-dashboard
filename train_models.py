"""
Train ML models for the Dubai Smart City Dashboard.
- Temperature Forecasting: Ridge Regression
- Traffic Prediction: Random Forest Regressor
"""

import pandas as pd
import numpy as np
import joblib
from pathlib import Path
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

MODELS_DIR = Path("models")
MODELS_DIR.mkdir(exist_ok=True)


def add_cyclical_features(df, col, period):
    """Encode a column as sin/cos for cyclical patterns."""
    df[f"{col}_sin"] = np.sin(2 * np.pi * df[col] / period)
    df[f"{col}_cos"] = np.cos(2 * np.pi * df[col] / period)
    return df


def train_temperature_model():
    """Train Ridge Regression for temperature forecasting."""
    print("\n" + "=" * 50)
    print("Training Temperature Forecasting Model")
    print("=" * 50)

    df = pd.read_csv("data/dubai_temperature.csv", parse_dates=["datetime"])
    df["hour"] = df["datetime"].dt.hour
    df["month"] = df["datetime"].dt.month
    df["day_of_year"] = df["datetime"].dt.dayofyear

    # Cyclical encoding
    df = add_cyclical_features(df, "hour", 24)
    df = add_cyclical_features(df, "month", 12)
    df = add_cyclical_features(df, "day_of_year", 365)

    # Lag features
    df["lag_1h"] = df["temperature_c"].shift(1)
    df["lag_24h"] = df["temperature_c"].shift(24)
    df["rolling_24h_mean"] = df["temperature_c"].rolling(24).mean()
    df["rolling_7d_mean"] = df["temperature_c"].rolling(168).mean()
    df = df.dropna()

    features = [
        "hour_sin", "hour_cos", "month_sin", "month_cos",
        "day_of_year_sin", "day_of_year_cos",
        "humidity_pct", "wind_speed_kmh",
        "lag_1h", "lag_24h", "rolling_24h_mean", "rolling_7d_mean",
    ]

    X = df[features].values
    y = df["temperature_c"].values

    # Temporal split (80/20)
    split = int(len(X) * 0.8)
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    model = Ridge(alpha=1.0)
    model.fit(X_train_scaled, y_train)

    y_pred = model.predict(X_test_scaled)

    r2 = r2_score(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))

    print(f"  R-squared: {r2:.4f}")
    print(f"  MAE:       {mae:.2f} C")
    print(f"  RMSE:      {rmse:.2f} C")
    print(f"  Train samples: {len(X_train)}, Test samples: {len(X_test)}")

    joblib.dump(model, MODELS_DIR / "temperature_model.pkl")
    joblib.dump(scaler, MODELS_DIR / "temperature_scaler.pkl")
    print("  -> Model saved to models/temperature_model.pkl")

    metrics = {"r2": round(r2, 4), "mae": round(mae, 2), "rmse": round(rmse, 2),
               "train_samples": len(X_train), "test_samples": len(X_test),
               "features": features}
    joblib.dump(metrics, MODELS_DIR / "temperature_metrics.pkl")
    return model, scaler, metrics


def train_traffic_model():
    """Train Random Forest for traffic volume prediction."""
    print("\n" + "=" * 50)
    print("Training Traffic Prediction Model")
    print("=" * 50)

    df = pd.read_csv("data/dubai_traffic.csv", parse_dates=["datetime"])
    df["hour"] = df["datetime"].dt.hour
    df["day_of_week"] = df["datetime"].dt.dayofweek
    df["month"] = df["datetime"].dt.month

    # Cyclical encoding
    df = add_cyclical_features(df, "hour", 24)
    df = add_cyclical_features(df, "day_of_week", 7)
    df = add_cyclical_features(df, "month", 12)

    # One-hot encode zones
    zone_dummies = pd.get_dummies(df["zone"], prefix="zone")
    df = pd.concat([df, zone_dummies], axis=1)

    # Lag features per zone
    df["lag_1h"] = df.groupby("zone")["vehicle_count"].shift(1)
    df["lag_24h"] = df.groupby("zone")["vehicle_count"].shift(24)
    df["rolling_3h"] = df.groupby("zone")["vehicle_count"].transform(lambda x: x.rolling(3).mean())
    df = df.dropna()

    zone_cols = [c for c in df.columns if c.startswith("zone_")]
    features = [
        "hour_sin", "hour_cos", "day_of_week_sin", "day_of_week_cos",
        "month_sin", "month_cos", "is_weekend",
        "lag_1h", "lag_24h", "rolling_3h",
    ] + zone_cols

    X = df[features].values
    y = df["vehicle_count"].values

    # Temporal split
    split = int(len(X) * 0.8)
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    model = RandomForestRegressor(n_estimators=100, max_depth=15, random_state=42, n_jobs=-1)
    model.fit(X_train_scaled, y_train)

    y_pred = model.predict(X_test_scaled)

    r2 = r2_score(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))

    print(f"  R-squared: {r2:.4f}")
    print(f"  MAE:       {mae:.2f} vehicles/hr")
    print(f"  RMSE:      {rmse:.2f} vehicles/hr")
    print(f"  Train samples: {len(X_train)}, Test samples: {len(X_test)}")

    # Feature importances
    importances = dict(zip(features, model.feature_importances_))
    top_features = sorted(importances.items(), key=lambda x: x[1], reverse=True)[:10]
    print("\n  Top 10 Feature Importances:")
    for feat, imp in top_features:
        print(f"    {feat}: {imp:.4f}")

    joblib.dump(model, MODELS_DIR / "traffic_model.pkl")
    joblib.dump(scaler, MODELS_DIR / "traffic_scaler.pkl")
    print("\n  -> Model saved to models/traffic_model.pkl")

    metrics = {"r2": round(r2, 4), "mae": round(mae, 2), "rmse": round(rmse, 2),
               "train_samples": len(X_train), "test_samples": len(X_test),
               "features": features, "feature_importances": importances}
    joblib.dump(metrics, MODELS_DIR / "traffic_metrics.pkl")
    return model, scaler, metrics


if __name__ == "__main__":
    print("Dubai Smart City - Model Training")
    train_temperature_model()
    train_traffic_model()
    print("\n" + "=" * 50)
    print("All models trained and saved!")
    print("=" * 50)
