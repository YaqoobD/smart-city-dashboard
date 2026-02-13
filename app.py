"""
Dubai Smart City AI Dashboard - Flask Application
"""

from flask import Flask, render_template, jsonify
import pandas as pd
import numpy as np
import joblib
from datetime import timedelta

app = Flask(__name__)

# Load datasets
temp_df = pd.read_csv("data/dubai_temperature.csv", parse_dates=["datetime"])
traffic_df = pd.read_csv("data/dubai_traffic.csv", parse_dates=["datetime"])
energy_df = pd.read_csv("data/dubai_energy.csv", parse_dates=["datetime"])
air_df = pd.read_csv("data/dubai_air_quality.csv", parse_dates=["datetime"])
water_df = pd.read_csv("data/dubai_water.csv", parse_dates=["datetime"])

# Load models and metrics
temp_model = joblib.load("models/temperature_model.pkl")
temp_scaler = joblib.load("models/temperature_scaler.pkl")
temp_metrics = joblib.load("models/temperature_metrics.pkl")

traffic_model = joblib.load("models/traffic_model.pkl")
traffic_scaler = joblib.load("models/traffic_scaler.pkl")
traffic_metrics = joblib.load("models/traffic_metrics.pkl")


def add_cyclical(val, period):
    return np.sin(2 * np.pi * val / period), np.cos(2 * np.pi * val / period)


@app.route("/")
def dashboard():
    return render_template("index.html")


@app.route("/api/overview")
def overview():
    latest_temp = temp_df.iloc[-1]
    latest_energy = energy_df.iloc[-1]
    latest_air = air_df.iloc[-1]
    latest_water = water_df.iloc[-1]

    # Total traffic across all zones for latest hour
    latest_hour = traffic_df["datetime"].max()
    latest_traffic = traffic_df[traffic_df["datetime"] == latest_hour]["vehicle_count"].sum()
    prev_hour = latest_hour - timedelta(hours=1)
    prev_traffic = traffic_df[traffic_df["datetime"] == prev_hour]["vehicle_count"].sum()
    traffic_change = ((latest_traffic - prev_traffic) / prev_traffic * 100) if prev_traffic else 0

    # Day-over-day changes
    prev_energy = energy_df.iloc[-2] if len(energy_df) > 1 else latest_energy
    energy_change = ((latest_energy["consumption_mwh"] - prev_energy["consumption_mwh"]) /
                     prev_energy["consumption_mwh"] * 100)

    return jsonify({
        "temperature": {
            "value": float(latest_temp["temperature_c"]),
            "feels_like": float(latest_temp["feels_like_c"]),
            "humidity": float(latest_temp["humidity_pct"]),
        },
        "traffic": {
            "value": int(latest_traffic),
            "change": round(float(traffic_change), 1),
        },
        "energy": {
            "value": round(float(latest_energy["consumption_mwh"]), 0),
            "solar": round(float(latest_energy["solar_generation_mwh"]), 0),
            "change": round(float(energy_change), 1),
        },
        "air_quality": {
            "aqi": int(latest_air["aqi"]),
            "category": latest_air["category"],
        },
        "water": {
            "value": round(float(latest_water["consumption_million_liters"]), 0),
            "recycled_pct": round(float(latest_water["recycled_water_pct"]), 1),
        },
    })


@app.route("/api/temperature")
def temperature_api():
    # Last 7 days of hourly data
    recent = temp_df.tail(168).copy()
    recent["datetime"] = recent["datetime"].dt.strftime("%Y-%m-%d %H:%M")

    # 24h forecast using model
    last_rows = temp_df.tail(168)
    last_row = temp_df.iloc[-1]
    forecast = []
    prev_temp = last_row["temperature_c"]
    rolling_24 = last_rows.tail(24)["temperature_c"].mean()
    rolling_7d = last_rows["temperature_c"].mean()

    for h in range(1, 25):
        future_dt = last_row["datetime"] + timedelta(hours=h)
        hr = future_dt.hour
        mo = future_dt.month
        doy = future_dt.timetuple().tm_yday

        hr_sin, hr_cos = add_cyclical(hr, 24)
        mo_sin, mo_cos = add_cyclical(mo, 12)
        doy_sin, doy_cos = add_cyclical(doy, 365)

        features = [
            hr_sin, hr_cos, mo_sin, mo_cos, doy_sin, doy_cos,
            last_row["humidity_pct"], last_row["wind_speed_kmh"],
            prev_temp, last_row["temperature_c"], rolling_24, rolling_7d,
        ]
        scaled = temp_scaler.transform([features])
        pred = temp_model.predict(scaled)[0]
        prev_temp = pred

        forecast.append({
            "datetime": future_dt.strftime("%Y-%m-%d %H:%M"),
            "temperature_c": round(float(pred), 1),
        })

    return jsonify({
        "actual": recent[["datetime", "temperature_c", "humidity_pct"]].to_dict("records"),
        "forecast": forecast,
    })


@app.route("/api/traffic")
def traffic_api():
    # Last 24 hours per zone
    last_dt = traffic_df["datetime"].max()
    cutoff = last_dt - timedelta(hours=24)
    recent = traffic_df[traffic_df["datetime"] > cutoff].copy()
    recent["datetime"] = recent["datetime"].dt.strftime("%Y-%m-%d %H:%M")

    zones_data = {}
    for zone in recent["zone"].unique():
        zone_data = recent[recent["zone"] == zone]
        zones_data[zone] = zone_data[["datetime", "vehicle_count", "avg_speed_kmh"]].to_dict("records")

    return jsonify({"zones": zones_data})


@app.route("/api/energy")
def energy_api():
    recent = energy_df.tail(30).copy()
    recent["datetime"] = recent["datetime"].dt.strftime("%Y-%m-%d")

    return jsonify({
        "data": recent[["datetime", "consumption_mwh", "solar_generation_mwh", "cooling_demand_pct"]].to_dict("records"),
    })


@app.route("/api/air-quality")
def air_quality_api():
    latest = air_df.iloc[-1]
    recent = air_df.tail(30).copy()
    recent["datetime"] = recent["datetime"].dt.strftime("%Y-%m-%d")

    return jsonify({
        "current": {
            "aqi": int(latest["aqi"]),
            "category": latest["category"],
            "pm25": float(latest["pm25"]),
            "pm10": float(latest["pm10"]),
            "no2": float(latest["no2"]),
            "o3": float(latest["o3"]),
            "so2": float(latest["so2"]),
        },
        "trend": recent[["datetime", "aqi"]].to_dict("records"),
    })


@app.route("/api/water")
def water_api():
    recent = water_df.tail(30).copy()
    recent["datetime"] = recent["datetime"].dt.strftime("%Y-%m-%d")

    return jsonify({
        "data": recent[["datetime", "consumption_million_liters", "desalination_output", "recycled_water_pct"]].to_dict("records"),
    })


@app.route("/api/model-performance")
def model_performance():
    # Feature importances for traffic model
    importances = traffic_metrics.get("feature_importances", {})
    top_features = sorted(importances.items(), key=lambda x: x[1], reverse=True)[:10]

    return jsonify({
        "temperature": {
            "algorithm": "Ridge Regression",
            "r2": temp_metrics["r2"],
            "mae": temp_metrics["mae"],
            "rmse": temp_metrics["rmse"],
            "train_samples": temp_metrics["train_samples"],
            "test_samples": temp_metrics["test_samples"],
        },
        "traffic": {
            "algorithm": "Random Forest",
            "r2": traffic_metrics["r2"],
            "mae": traffic_metrics["mae"],
            "rmse": traffic_metrics["rmse"],
            "train_samples": traffic_metrics["train_samples"],
            "test_samples": traffic_metrics["test_samples"],
        },
        "feature_importances": [{"feature": f, "importance": round(i, 4)} for f, i in top_features],
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
