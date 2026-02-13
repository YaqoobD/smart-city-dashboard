/**
 * Dubai Smart City AI Dashboard - Frontend Logic
 */

const COLORS = {
    accent: '#00d4aa',
    accentSecondary: '#00b4d8',
    danger: '#e94560',
    warning: '#f5a623',
    purple: '#a855f7',
    zones: ['#00d4aa', '#00b4d8', '#e94560', '#f5a623', '#a855f7'],
    gridColor: 'rgba(255, 255, 255, 0.05)',
    textColor: '#888',
};

const chartDefaults = {
    responsive: true,
    maintainAspectRatio: true,
    plugins: {
        legend: {
            labels: { color: COLORS.textColor, font: { size: 11 } }
        }
    },
    scales: {
        x: {
            ticks: { color: COLORS.textColor, maxTicksLimit: 8, font: { size: 10 } },
            grid: { color: COLORS.gridColor },
        },
        y: {
            ticks: { color: COLORS.textColor, font: { size: 10 } },
            grid: { color: COLORS.gridColor },
        },
    },
};

// Fetch and render all data on load
document.addEventListener('DOMContentLoaded', () => {
    fetchOverview();
    fetchTemperature();
    fetchTraffic();
    fetchEnergy();
    fetchAirQuality();
    fetchWater();
    fetchModelPerformance();
});

// KPI Overview
async function fetchOverview() {
    const res = await fetch('/api/overview');
    const data = await res.json();

    document.getElementById('temp-value').textContent = `${data.temperature.value}\u00B0C`;
    document.getElementById('temp-sub').textContent =
        `Feels like ${data.temperature.feels_like}\u00B0C \u00B7 ${data.temperature.humidity}% humidity`;

    document.getElementById('traffic-value').textContent = data.traffic.value.toLocaleString();
    const tChange = data.traffic.change;
    document.getElementById('traffic-sub').innerHTML =
        `<span class="${tChange >= 0 ? 'positive' : 'negative'}">${tChange >= 0 ? '+' : ''}${tChange}%</span> vs last hour`;

    document.getElementById('energy-value').textContent = `${data.energy.value.toLocaleString()} MWh`;
    document.getElementById('energy-sub').textContent = `Solar: ${data.energy.solar} MWh`;

    document.getElementById('air-value').textContent = `AQI ${data.air_quality.aqi}`;
    document.getElementById('air-sub').textContent = data.air_quality.category;
    const airCard = document.getElementById('kpi-air');
    if (data.air_quality.aqi > 100) {
        airCard.style.borderColor = 'rgba(233, 69, 96, 0.4)';
    }

    document.getElementById('water-value').textContent = `${data.water.value} ML`;
    document.getElementById('water-sub').textContent = `Recycled: ${data.water.recycled_pct}%`;
}

// Temperature Chart
async function fetchTemperature() {
    const res = await fetch('/api/temperature');
    const data = await res.json();

    // Show last 48 hours of actual + 24h forecast
    const actual = data.actual.slice(-48);
    const forecast = data.forecast;

    const labels = [
        ...actual.map(d => d.datetime.slice(11, 16)),
        ...forecast.map(d => d.datetime.slice(11, 16)),
    ];

    new Chart(document.getElementById('tempChart'), {
        type: 'line',
        data: {
            labels,
            datasets: [
                {
                    label: 'Actual (\u00B0C)',
                    data: [...actual.map(d => d.temperature_c), ...Array(forecast.length).fill(null)],
                    borderColor: COLORS.accent,
                    backgroundColor: 'rgba(0, 212, 170, 0.08)',
                    fill: true,
                    tension: 0.4,
                    pointRadius: 0,
                    borderWidth: 2,
                },
                {
                    label: 'ML Forecast (\u00B0C)',
                    data: [...Array(actual.length).fill(null), ...forecast.map(d => d.temperature_c)],
                    borderColor: COLORS.danger,
                    borderDash: [6, 4],
                    tension: 0.4,
                    pointRadius: 2,
                    borderWidth: 2,
                },
            ],
        },
        options: { ...chartDefaults },
    });
}

// Traffic Chart
async function fetchTraffic() {
    const res = await fetch('/api/traffic');
    const data = await res.json();

    const zoneNames = Object.keys(data.zones);
    const firstZone = data.zones[zoneNames[0]];
    const labels = firstZone.map(d => d.datetime.slice(11, 16));

    const datasets = zoneNames.map((zone, i) => ({
        label: zone.replace(/_/g, ' '),
        data: data.zones[zone].map(d => d.vehicle_count),
        borderColor: COLORS.zones[i],
        backgroundColor: 'transparent',
        tension: 0.4,
        pointRadius: 0,
        borderWidth: 2,
    }));

    new Chart(document.getElementById('trafficChart'), {
        type: 'line',
        data: { labels, datasets },
        options: { ...chartDefaults },
    });
}

// Energy Chart
async function fetchEnergy() {
    const res = await fetch('/api/energy');
    const data = await res.json();

    const labels = data.data.map(d => d.datetime.slice(5));

    new Chart(document.getElementById('energyChart'), {
        type: 'line',
        data: {
            labels,
            datasets: [
                {
                    label: 'Consumption (MWh)',
                    data: data.data.map(d => d.consumption_mwh),
                    borderColor: COLORS.warning,
                    backgroundColor: 'rgba(245, 166, 35, 0.08)',
                    fill: true,
                    tension: 0.4,
                    pointRadius: 0,
                    borderWidth: 2,
                },
                {
                    label: 'Solar Generation (MWh)',
                    data: data.data.map(d => d.solar_generation_mwh),
                    borderColor: COLORS.accent,
                    backgroundColor: 'rgba(0, 212, 170, 0.08)',
                    fill: true,
                    tension: 0.4,
                    pointRadius: 0,
                    borderWidth: 2,
                },
            ],
        },
        options: { ...chartDefaults },
    });
}

// Air Quality Chart
async function fetchAirQuality() {
    const res = await fetch('/api/air-quality');
    const data = await res.json();

    const labels = data.trend.map(d => d.datetime.slice(5));
    const values = data.trend.map(d => d.aqi);

    const bgColors = values.map(v => {
        if (v <= 50) return 'rgba(0, 212, 170, 0.6)';
        if (v <= 100) return 'rgba(245, 166, 35, 0.6)';
        return 'rgba(233, 69, 96, 0.6)';
    });

    new Chart(document.getElementById('airChart'), {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                label: 'AQI',
                data: values,
                backgroundColor: bgColors,
                borderRadius: 4,
                borderWidth: 0,
            }],
        },
        options: {
            ...chartDefaults,
            plugins: {
                ...chartDefaults.plugins,
                legend: { display: false },
            },
        },
    });
}

// Water Chart
async function fetchWater() {
    const res = await fetch('/api/water');
    const data = await res.json();

    const labels = data.data.map(d => d.datetime.slice(5));

    new Chart(document.getElementById('waterChart'), {
        type: 'bar',
        data: {
            labels,
            datasets: [
                {
                    label: 'Consumption (ML)',
                    data: data.data.map(d => d.consumption_million_liters),
                    backgroundColor: 'rgba(0, 180, 216, 0.5)',
                    borderRadius: 4,
                },
                {
                    label: 'Desalination (ML)',
                    data: data.data.map(d => d.desalination_output),
                    backgroundColor: 'rgba(0, 212, 170, 0.3)',
                    borderRadius: 4,
                },
            ],
        },
        options: { ...chartDefaults },
    });
}

// Model Performance
async function fetchModelPerformance() {
    const res = await fetch('/api/model-performance');
    const data = await res.json();

    // Metrics table
    const tbody = document.getElementById('metricsBody');
    tbody.innerHTML = `
        <tr>
            <td>Temperature</td>
            <td>${data.temperature.algorithm}</td>
            <td>${data.temperature.r2}</td>
            <td>${data.temperature.mae}</td>
            <td>${data.temperature.rmse}</td>
        </tr>
        <tr>
            <td>Traffic</td>
            <td>${data.traffic.algorithm}</td>
            <td>${data.traffic.r2}</td>
            <td>${data.traffic.mae}</td>
            <td>${data.traffic.rmse}</td>
        </tr>
    `;

    // Feature importance chart
    const features = data.feature_importances;
    new Chart(document.getElementById('importanceChart'), {
        type: 'bar',
        data: {
            labels: features.map(f => f.feature.replace(/_/g, ' ')),
            datasets: [{
                label: 'Importance',
                data: features.map(f => f.importance),
                backgroundColor: COLORS.zones.concat(COLORS.zones),
                borderRadius: 4,
            }],
        },
        options: {
            ...chartDefaults,
            indexAxis: 'y',
            plugins: {
                ...chartDefaults.plugins,
                legend: { display: false },
            },
        },
    });
}
