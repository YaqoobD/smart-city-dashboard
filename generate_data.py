"""
Generate synthetic Dubai Smart City datasets with realistic patterns.
Produces 5 CSV files in the data/ directory.
"""

import pandas as pd
import numpy as np
from pathlib import Path

np.random.seed(42)
DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)


def generate_temperature_data():
    """3 years of hourly Dubai temperature data with realistic seasonal/daily patterns."""
    print("Generating temperature data...")
    dates = pd.date_range("2022-01-01", "2024-12-31", freq="h")

    day_of_year = dates.dayofyear
    hour = dates.hour

    # Seasonal: peaks in July/Aug (~45C), lows in Jan/Feb (~20C)
    seasonal = 14 * np.sin(2 * np.pi * (day_of_year - 80) / 365)
    base_temp = 30

    # Daily cycle: hottest at 14:00, coolest at 05:00
    daily = 5 * np.sin(2 * np.pi * (hour - 6) / 24)

    noise = np.random.normal(0, 1.5, len(dates))
    temperature = base_temp + seasonal + daily + noise
    temperature = np.clip(temperature, 12, 52)

    # Humidity: inversely correlated with temperature
    humidity = 80 - 1.2 * (temperature - 20) + np.random.normal(0, 5, len(dates))
    humidity = np.clip(humidity, 15, 95)

    # Wind speed: higher in afternoon
    wind = 12 + 5 * np.sin(2 * np.pi * (hour - 10) / 24) + np.random.exponential(3, len(dates))
    wind = np.clip(wind, 2, 50)

    # Solar radiation: peaks at noon, zero at night
    solar = np.where(
        (hour >= 6) & (hour <= 18),
        800 * np.sin(np.pi * (hour - 6) / 12) * (1 + 0.2 * np.sin(2 * np.pi * (day_of_year - 172) / 365)),
        0,
    )
    solar = solar + np.random.normal(0, 30, len(dates))
    solar = np.clip(solar, 0, 1100)

    # Feels like (simplified heat index)
    feels_like = temperature + 0.05 * humidity + np.random.normal(0, 0.5, len(dates))

    df = pd.DataFrame(
        {
            "datetime": dates,
            "temperature_c": np.round(temperature, 1),
            "humidity_pct": np.round(humidity, 1),
            "wind_speed_kmh": np.round(wind, 1),
            "solar_radiation": np.round(solar, 1),
            "feels_like_c": np.round(feels_like, 1),
        }
    )
    df.to_csv(DATA_DIR / "dubai_temperature.csv", index=False)
    print(f"  -> {len(df)} rows saved to data/dubai_temperature.csv")
    return df


def generate_traffic_data():
    """Hourly traffic data for 5 Dubai zones with rush hour and weekend patterns."""
    print("Generating traffic data...")
    dates = pd.date_range("2022-01-01", "2024-12-31", freq="h")

    zones = {
        "Sheikh_Zayed_Road": 3500,
        "Downtown": 2200,
        "Marina": 1800,
        "Deira": 2000,
        "Business_Bay": 2500,
    }

    records = []
    for dt in dates:
        hour = dt.hour
        dow = dt.dayofweek
        # UAE weekend: Friday (4) and Saturday (5)
        is_weekend = 1 if dow in [4, 5] else 0

        # Rush hour multiplier
        if is_weekend:
            rush = 1.0 + 0.3 * np.sin(np.pi * max(0, hour - 16) / 8) if 16 <= hour <= 23 else 0.7
        else:
            morning_rush = 1.5 * np.exp(-0.5 * ((hour - 8) / 1.5) ** 2)
            evening_rush = 1.4 * np.exp(-0.5 * ((hour - 17.5) / 1.5) ** 2)
            rush = 1.0 + morning_rush + evening_rush

        # Night reduction
        if 0 <= hour <= 5:
            rush *= 0.25
        elif 22 <= hour <= 23:
            rush *= 0.5

        for zone, base in zones.items():
            count = base * rush + np.random.normal(0, base * 0.1)
            count = max(50, int(count))
            avg_speed = 80 - 0.008 * count + np.random.normal(0, 5)
            avg_speed = np.clip(avg_speed, 10, 120)
            congestion = min(10, max(0, count / (base * 0.4) - 1))

            records.append(
                {
                    "datetime": dt,
                    "zone": zone,
                    "vehicle_count": count,
                    "avg_speed_kmh": round(avg_speed, 1),
                    "congestion_index": round(congestion, 2),
                    "is_weekend": is_weekend,
                }
            )

    df = pd.DataFrame(records)
    df.to_csv(DATA_DIR / "dubai_traffic.csv", index=False)
    print(f"  -> {len(df)} rows saved to data/dubai_traffic.csv")
    return df


def generate_energy_data():
    """Daily energy consumption with temperature correlation and solar generation."""
    print("Generating energy data...")
    dates = pd.date_range("2022-01-01", "2024-12-31", freq="D")
    day_of_year = dates.dayofyear

    temp_avg = 30 + 14 * np.sin(2 * np.pi * (day_of_year - 80) / 365) + np.random.normal(0, 2, len(dates))

    # Energy consumption driven by temperature (AC cooling)
    base_energy = 8000  # MWh
    cooling = np.where(temp_avg > 25, (temp_avg - 25) * 200, 0)
    weekend_factor = np.where(dates.dayofweek.isin([4, 5]), 0.85, 1.0)
    # Year-over-year growth
    year_growth = 1 + 0.03 * (dates.year - 2022)

    consumption = (base_energy + cooling + np.random.normal(0, 300, len(dates))) * weekend_factor * year_growth
    consumption = np.clip(consumption, 5000, 20000)

    peak_demand = consumption / 16 + np.random.normal(0, 20, len(dates))

    # Solar generation: peaks in summer
    solar_base = 1200 + 400 * np.sin(2 * np.pi * (day_of_year - 80) / 365)
    solar_gen = solar_base + np.random.normal(0, 100, len(dates))
    solar_gen = np.clip(solar_gen, 200, 2000)

    cooling_pct = np.where(temp_avg > 25, 40 + (temp_avg - 25) * 2, 20) + np.random.normal(0, 3, len(dates))
    cooling_pct = np.clip(cooling_pct, 15, 75)

    df = pd.DataFrame(
        {
            "datetime": dates,
            "consumption_mwh": np.round(consumption, 1),
            "peak_demand_mw": np.round(peak_demand, 1),
            "solar_generation_mwh": np.round(solar_gen, 1),
            "temperature_avg_c": np.round(temp_avg, 1),
            "cooling_demand_pct": np.round(cooling_pct, 1),
        }
    )
    df.to_csv(DATA_DIR / "dubai_energy.csv", index=False)
    print(f"  -> {len(df)} rows saved to data/dubai_energy.csv")
    return df


def generate_air_quality_data():
    """Daily AQI data with dust storm spikes in spring."""
    print("Generating air quality data...")
    dates = pd.date_range("2022-01-01", "2024-12-31", freq="D")
    day_of_year = dates.dayofyear

    # Base AQI: generally good (30-60)
    base_aqi = 45 + 10 * np.sin(2 * np.pi * (day_of_year - 60) / 365)
    noise = np.random.exponential(8, len(dates))

    # Dust storms: Mar-May, random spikes
    dust_mask = (day_of_year >= 60) & (day_of_year <= 150)
    dust_spikes = np.where(dust_mask & (np.random.random(len(dates)) < 0.08), np.random.uniform(80, 200, len(dates)), 0)

    aqi = base_aqi + noise + dust_spikes
    aqi = np.clip(aqi, 15, 350).astype(int)

    pm25 = aqi * 0.4 + np.random.normal(0, 3, len(dates))
    pm10 = aqi * 0.8 + np.random.normal(0, 5, len(dates))
    no2 = 15 + aqi * 0.15 + np.random.normal(0, 3, len(dates))
    o3 = 30 + 15 * np.sin(2 * np.pi * (day_of_year - 172) / 365) + np.random.normal(0, 5, len(dates))
    so2 = 5 + aqi * 0.05 + np.random.normal(0, 1, len(dates))

    categories = []
    for a in aqi:
        if a <= 50:
            categories.append("Good")
        elif a <= 100:
            categories.append("Moderate")
        elif a <= 150:
            categories.append("Unhealthy for Sensitive Groups")
        else:
            categories.append("Unhealthy")

    df = pd.DataFrame(
        {
            "datetime": dates,
            "aqi": aqi,
            "pm25": np.round(np.clip(pm25, 1, 300), 1),
            "pm10": np.round(np.clip(pm10, 2, 500), 1),
            "no2": np.round(np.clip(no2, 2, 100), 1),
            "o3": np.round(np.clip(o3, 5, 120), 1),
            "so2": np.round(np.clip(so2, 1, 50), 1),
            "category": categories,
        }
    )
    df.to_csv(DATA_DIR / "dubai_air_quality.csv", index=False)
    print(f"  -> {len(df)} rows saved to data/dubai_air_quality.csv")
    return df


def generate_water_data():
    """Daily water consumption with seasonal and desalination patterns."""
    print("Generating water data...")
    dates = pd.date_range("2022-01-01", "2024-12-31", freq="D")
    day_of_year = dates.dayofyear

    temp_avg = 30 + 14 * np.sin(2 * np.pi * (day_of_year - 80) / 365)

    # Water consumption: higher in summer
    base = 800  # million liters
    seasonal = np.where(temp_avg > 30, (temp_avg - 30) * 15, 0)
    weekend_factor = np.where(dates.dayofweek.isin([4, 5]), 0.92, 1.0)

    consumption = (base + seasonal + np.random.normal(0, 30, len(dates))) * weekend_factor
    consumption = np.clip(consumption, 600, 1300)

    # Desalination output tracks consumption with small lag
    desal = consumption * 0.9 + np.random.normal(0, 20, len(dates))
    desal = np.clip(desal, 500, 1200)

    recycled_pct = 15 + 5 * (dates.year - 2022) + np.random.normal(0, 2, len(dates))
    recycled_pct = np.clip(recycled_pct, 8, 35)

    df = pd.DataFrame(
        {
            "datetime": dates,
            "consumption_million_liters": np.round(consumption, 1),
            "desalination_output": np.round(desal, 1),
            "recycled_water_pct": np.round(recycled_pct, 1),
            "temperature_avg_c": np.round(temp_avg, 1),
        }
    )
    df.to_csv(DATA_DIR / "dubai_water.csv", index=False)
    print(f"  -> {len(df)} rows saved to data/dubai_water.csv")
    return df


if __name__ == "__main__":
    print("=" * 50)
    print("Dubai Smart City - Data Generation")
    print("=" * 50)
    generate_temperature_data()
    generate_traffic_data()
    generate_energy_data()
    generate_air_quality_data()
    generate_water_data()
    print("\nAll datasets generated successfully!")
