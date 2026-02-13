# Dubai Smart City AI Dashboard

**AI-Powered Urban Intelligence Dashboard aligned with UAE Vision 2031**

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-green?logo=flask&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.3-orange?logo=scikitlearn&logoColor=white)
![Chart.js](https://img.shields.io/badge/Chart.js-4.4-pink?logo=chartdotjs&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow)

## Dashboard Preview

![Dubai Smart City Dashboard](screenshots/dashboard.png)

## Overview

A machine learning-powered smart city monitoring dashboard that tracks 5 key urban metrics for Dubai: **Temperature, Traffic, Energy, Air Quality, and Water Usage**. Features real-time ML predictions using trained models with interactive visualizations.

Built as a portfolio project demonstrating full-stack AI/ML engineering skills — from data generation and model training to REST API design and interactive frontend visualization.

## Features

- **24-hour Temperature Forecasting** using Ridge Regression (R² = 0.986, MAE = 1.06°C)
- **Traffic Volume Prediction** across 5 major Dubai zones using Random Forest (R² = 0.990)
- **Interactive Chart.js Visualizations** with dark theme UI
- **Real-time KPI Monitoring** — 5 metric cards with live indicators
- **Feature Importance Analysis** and model performance metrics
- **Responsive Design** for desktop and mobile
- **Synthetic Dubai Data** with realistic patterns (seasonal climate, UAE weekends, dust storms)

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.10, Flask |
| ML/Data | scikit-learn, pandas, numpy |
| Frontend | HTML5, CSS3, JavaScript, Chart.js |
| Data | Synthetic datasets modeled on Dubai climate and urban patterns |

## ML Models

### Temperature Forecasting — Ridge Regression

| Metric | Value |
|--------|-------|
| R² Score | 0.9858 |
| MAE | 1.06°C |
| RMSE | 1.33°C |
| Training Samples | 20,891 |
| Test Samples | 5,223 |

**Features:** Cyclical time encoding (sin/cos for hour, month, day-of-year), humidity, wind speed, lag temperatures (1h, 24h), rolling means (24h, 7-day)

### Traffic Volume Prediction — Random Forest

| Metric | Value |
|--------|-------|
| R² Score | 0.9901 |
| MAE | 145.61 vehicles/hr |
| RMSE | 188.15 vehicles/hr |
| Training Samples | 105,028 |
| Test Samples | 26,257 |

**Features:** Cyclical time encoding, zone one-hot encoding, weekend flag, lag counts (1h, 24h), rolling 3h average

**Top Feature Importances:** Rolling 3h average (63%), 24h lag (26%), hour cyclical (6%)

## Dashboard Sections

| Section | Description |
|---------|-------------|
| KPI Cards | Current temperature, traffic volume, energy consumption, AQI, water usage |
| Temperature Forecast | 48h actual data + 24h ML prediction with dashed forecast line |
| Traffic by Zone | 24h vehicle counts for Sheikh Zayed Road, Downtown, Marina, Deira, Business Bay |
| Energy Consumption | 30-day trend — total consumption vs solar generation |
| Air Quality Index | 30-day AQI with color-coded bars (Green/Yellow/Red) |
| Water Usage | Daily consumption vs desalination output |
| ML Insights | Feature importance horizontal bar chart + model performance metrics table |

## Setup & Run

```bash
# Clone the repository
git clone https://github.com/YaqoobD/smart-city-dashboard.git
cd smart-city-dashboard

# Install dependencies
pip install -r requirements.txt

# Generate synthetic Dubai data
python3 generate_data.py

# Train ML models
python3 train_models.py

# Run the dashboard
python3 app.py
```

Open your browser at **http://localhost:5000**

## Project Structure

```
smart-city-dashboard/
├── app.py                    # Flask application with 7 API endpoints
├── generate_data.py          # Synthetic Dubai data generator (5 datasets)
├── train_models.py           # ML model training pipeline (2 models)
├── requirements.txt          # Python dependencies
├── data/
│   ├── dubai_temperature.csv # 26,281 hourly records (2022-2024)
│   ├── dubai_traffic.csv     # 131,405 records across 5 zones
│   ├── dubai_energy.csv      # 1,096 daily records
│   ├── dubai_air_quality.csv # 1,096 daily records
│   └── dubai_water.csv       # 1,096 daily records
├── models/
│   ├── temperature_model.pkl # Trained Ridge Regression
│   ├── traffic_model.pkl     # Trained Random Forest
│   └── *_scaler.pkl          # StandardScaler for feature normalization
├── static/
│   ├── css/style.css         # Dark theme dashboard styles
│   └── js/dashboard.js       # Chart.js rendering and API integration
├── templates/
│   └── index.html            # Single-page dashboard template
└── screenshots/
    └── dashboard.png         # Dashboard preview
```

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /` | Dashboard page |
| `GET /api/overview` | KPI summary (temp, traffic, energy, AQI, water) |
| `GET /api/temperature` | 7-day actuals + 24h ML forecast |
| `GET /api/traffic` | 24h traffic data by zone |
| `GET /api/energy` | 30-day energy consumption trends |
| `GET /api/air-quality` | Current AQI + 30-day trend |
| `GET /api/water` | 30-day water usage data |
| `GET /api/model-performance` | ML model metrics + feature importances |

## Author

**Yaqoob David** — Data Scientist & AI Engineer | Berlin, Germany

## License

This project is licensed under the MIT License.
