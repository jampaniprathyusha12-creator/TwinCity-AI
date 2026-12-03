
/* ==========================================
   TWINCITY AI - SMART CITY DASHBOARD
   CORRECTED SCRIPT.JS
========================================== */

const API_BASE = "https://twincity-ai-backend.onrender.com/api";

let trafficChart = null;
let energyChart = null;

let simulationRunning = false;
let simulationPaused = false;

let trafficHistory = [];
let energyHistory = [];

let analyticsHistory = [];


/* ==========================================
   HELPERS
========================================== */

async function fetchAPI(endpoint) {
    try {
        const response = await fetch(`${API_BASE}${endpoint}`);

        if (!response.ok) {
            throw new Error(`HTTP Error: ${response.status}`);
        }

        return await response.json();

    } catch (error) {
        console.error(`API error (${endpoint}):`, error);
        return null;
    }
}

function formatNumber(value) {
    return Number(value || 0).toLocaleString();
}

function getStatus(value) {
    if (value >= 85) return "Critical";
    if (value >= 65) return "High";
    if (value >= 40) return "Moderate";
    return "Low";
}

function getZoneClass(value) {
    if (value >= 85) return "critical";
    if (value >= 65) return "high";
    if (value >= 40) return "moderate";
    return "low";
}

function safeValue(value, fallback = 0) {
    return Number.isFinite(Number(value)) ? Number(value) : fallback;
}


/* ==========================================
   CITY STATUS
========================================== */

async function updateCityStatus() {

    const data = await fetchAPI("/city-status");

    if (!data) return;

    const healthElement = document.getElementById("cityHealthScore");
    const vehiclesElement = document.getElementById("vehiclesCount");
    const energyElement = document.getElementById("energyUsage");
    const populationElement = document.getElementById("populationFlow");
    const airElement = document.getElementById("airQuality");

    if (healthElement) {
        healthElement.textContent = `${data.city_health}%`;
    }

    if (vehiclesElement) {
        vehiclesElement.textContent = formatNumber(data.vehicles);
    }

    if (energyElement) {
        energyElement.textContent = `${data.energy_usage}%`;
    }

    if (populationElement) {
        populationElement.textContent = `${data.population_flow}%`;
    }

    if (airElement) {
        airElement.textContent = `${data.air_quality} AQI`;
    }

    updateFloatingStats(data);
    updateCharts(data);
    updateCityHealth(data);
}


/* ==========================================
   FLOATING CITY STATS
========================================== */

function updateFloatingStats(data) {

    const traffic = document.querySelector(".traffic-float strong");
    const energy = document.querySelector(".energy-float strong");
    const air = document.querySelector(".air-float strong");

    if (traffic) {
        traffic.textContent = data.traffic_level;
    }

    if (energy) {
        energy.textContent = `${data.energy_usage}%`;
    }

    if (air) {
        air.textContent = data.air_quality <= 50
            ? "Good"
            : data.air_quality <= 100
                ? "Moderate"
                : "Poor";
    }

    const trafficFloat = document.querySelector(".traffic-float span");
    const energyFloat = document.querySelector(".energy-float span");
    const airFloat = document.querySelector(".air-float span");

    if (trafficFloat) {
        trafficFloat.textContent = `${data.congestion}% congestion`;
    }

    if (energyFloat) {
        energyFloat.textContent = "Live energy demand";
    }

    if (airFloat) {
        airFloat.textContent = `${data.air_quality} AQI`;
    }
}


/* ==========================================
   CITY HEALTH
========================================== */

function updateCityHealth(data) {

    const health = safeValue(data.city_health);

    const statusElement = document.getElementById("healthStatus");
    const changeElement = document.getElementById("healthChange");

    if (statusElement) {

        if (health >= 80) {
            statusElement.textContent = "● Excellent";
            statusElement.className = "good";

        } else if (health >= 60) {
            statusElement.textContent = "● Good";
            statusElement.className = "good";

        } else if (health >= 40) {
            statusElement.textContent = "● Moderate";
            statusElement.className = "";

        } else {
            statusElement.textContent = "● Poor";
            statusElement.className = "";
        }
    }

    if (changeElement) {
        changeElement.textContent = "● Live status";
    }
}


/* ==========================================
   CHARTS
========================================== */

function initializeCharts() {

    const trafficCanvas = document.getElementById("trafficChart");
    const energyCanvas = document.getElementById("energyChart");

    if (!trafficCanvas || !energyCanvas || typeof Chart === "undefined") {
        console.warn("Chart.js or chart canvas missing.");
        return;
    }

    trafficChart = new Chart(trafficCanvas, {
        type: "line",
        data: {
            labels: [],
            datasets: [{
                label: "Congestion",
                data: [],
                borderColor: "#08bfff",
                backgroundColor: "rgba(8,191,255,0.15)",
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    min: 0,
                    max: 100,
                    ticks: {
                        color: "#91a9c4",
                        maxTicksLimit: 5
                    },
                    grid: {
                        color: "rgba(100,150,200,0.1)"
                    }
                },
                x: {
                    ticks: {
                        color: "#91a9c4",
                        maxTicksLimit: 6
                    },
                    grid: {
                        display: false
                    }
                }
            }
        }
    });

    energyChart = new Chart(energyCanvas, {
        type: "line",
        data: {
            labels: [],
            datasets: [{
                label: "Energy Usage",
                data: [],
                borderColor: "#39e879",
                backgroundColor: "rgba(57,232,121,0.1)",
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    min: 0,
                    max: 100,
                    ticks: {
                        color: "#91a9c4",
                        maxTicksLimit: 5
                    },
                    grid: {
                        color: "rgba(100,150,200,0.1)"
                    }
                },
                x: {
                    ticks: {
                        color: "#91a9c4",
                        maxTicksLimit: 6
                    },
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
}


function updateCharts(data) {

    if (!trafficChart || !energyChart) return;

    const time = new Date().toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit"
    });

    trafficHistoryAdd(time, safeValue(data.congestion));
    energyHistoryAdd(time, safeValue(data.energy_usage));

    trafficChart.data.labels = trafficHistory.map(item => item.time);
    trafficChart.data.datasets[0].data = trafficHistory.map(item => item.value);

    energyChart.data.labels = energyHistory.map(item => item.time);
    energyChart.data.datasets[0].data = energyHistory.map(item => item.value);

    trafficChart.update("none");
    energyChart.update("none");
}

function trafficHistoryAdd(time, value) {

    trafficHistory.push({ time, value });

    if (trafficHistory.length > 12) {
        trafficHistory.shift();
    }
}

function energyHistoryAdd(time, value) {

    energyHistory.push({ time, value });

    if (energyHistory.length > 12) {
        energyHistory.shift();
    }
}


/* ==========================================
   CITY ZONES
   FIXED: RESPONSIVE SMALL CARD TEXT
========================================== */

async function updateZones() {

    const data = await fetchAPI("/zones");

    if (!data || !data.zones) return;

    const zoneMap = document.getElementById("zoneMap");

    if (!zoneMap) return;

    zoneMap.innerHTML = "";

    Object.entries(data.zones).forEach(([zoneId, zone]) => {

        const congestion = safeValue(zone.congestion);
        const health = safeValue(zone.health);
        const status = getStatus(congestion);
        const zoneClass = getZoneClass(congestion);

        const card = document.createElement("div");

        card.className = `zone-cell ${zoneClass}`;

        card.innerHTML = `
            <span class="zone-name">${zone.name}</span>
            <span class="zone-congestion">${congestion}%</span>
            <span class="zone-health">Health: ${health}%</span>
            <span class="zone-level">${status}</span>
        `;

        zoneMap.appendChild(card);
    });
}


/* ==========================================
   CITY ALERTS
========================================== */

async function updateAlerts() {

    const data = await fetchAPI("/city-alerts");

    if (!data || !data.alerts) return;

    const container = document.getElementById("city-alerts-container");
    const count = document.getElementById("alert-count");

    if (!container) return;

    if (count) {
        count.textContent = `${data.total} Alerts`;
    }

    container.innerHTML = "";

    data.alerts.forEach(alert => {

        const card = document.createElement("div");

        card.className = `alert-card ${alert.type}`;

        card.innerHTML = `
            <div class="alert-icon">
                ${alert.type === "critical" ? "🚨" :
                alert.type === "warning" ? "⚠️" : "ℹ️"}
            </div>

            <div class="alert-content">
                <div class="alert-title">${alert.title}</div>
                <div class="alert-message">${alert.message}</div>

                <span class="alert-severity">
                    ${alert.type}
                </span>
            </div>
        `;

        container.appendChild(card);
    });
}


/* ==========================================
   AI PREDICTIONS
========================================== */


async function updateAIPredictions() {

    const data = await fetchAPI("/ai-predictions");

    const container = document.getElementById("ai-predictions-container");

    if (!container) return;

    // Support both direct list and wrapped API responses
    const predictions = Array.isArray(data)
        ? data
        : data?.predictions;

    if (!Array.isArray(predictions) || predictions.length === 0) {
        container.innerHTML = `
            <div class="prediction-error">
                AI predictions unavailable
            </div>
        `;
        return;
    }

    container.innerHTML = "";

    predictions.forEach(prediction => {

        const risk = String(
            prediction.risk_level || "Low"
        ).toLowerCase();

        const card = document.createElement("div");

        card.className = "prediction-card";

        card.innerHTML = `
            <h3>${prediction.zone}</h3>

            <div class="prediction-value">
                ${Number(prediction.predicted_congestion).toFixed(2)}%
            </div>

            <div class="prediction-change">
                Current: ${prediction.current_congestion}%<br>
                Predicted pollution: ${prediction.predicted_pollution}
            </div>

            <span class="prediction-risk ${risk}">
                ${prediction.risk_level} Risk
            </span>

            <div class="prediction-change">
                Forecast: ${prediction.prediction_time}
            </div>

            <div class="prediction-change">
                Model: ${prediction.prediction_model || "AI Prediction"}
            </div>
        `;

        container.appendChild(card);
    });
}

/* ==========================================
   ANALYTICS
========================================== */

async function updateAnalytics() {

    const data = await fetchAPI("/analytics");

    if (!data || !data.analytics) return;

    const analytics = data.analytics;

    analyticsHistory.push(analytics);

    if (analyticsHistory.length > 50) {
        analyticsHistory.shift();
    }

    const records = document.getElementById("analyticsRecords");
    const congestion = document.getElementById("averageCongestion");
    const energy = document.getElementById("averageEnergy");
    const health = document.getElementById("averageHealth");
    const status = document.getElementById("analyticsStatus");

    if (records) {
        records.textContent = analyticsHistory.length;
    }

    const avg = key =>
        analyticsHistory.reduce((sum, item) => sum + safeValue(item[key]), 0)
        / Math.max(analyticsHistory.length, 1);

    if (congestion) {
        congestion.textContent = `${avg("congestion").toFixed(1)}%`;
    }

    if (energy) {
        energy.textContent = `${avg("energy_usage").toFixed(1)}%`;
    }

    if (health) {
        health.textContent = `${avg("city_health").toFixed(1)}%`;
    }

    if (status) {
        status.textContent = "Analytics updating live";
    }
}


/* ==========================================
   SIMULATION CONTROLS
========================================== */

async function runSimulation() {

    const scenarioElement = document.getElementById("scenario");
    const status = document.getElementById("simulationStatus");

    if (!scenarioElement) return;

    const scenario = scenarioElement.value;

    if (status) {
        status.textContent = `Running ${scenario} simulation...`;
    }

    try {

        const response = await fetch(
            `${API_BASE}/run-simulation/${scenario}`,
            { method: "POST" }
        );

        if (!response.ok) {
            throw new Error("Simulation failed");
        }

        const data = await response.json();

        simulationRunning = true;
        simulationPaused = false;

        if (status) {
            status.textContent = `${scenario.toUpperCase()} simulation running`;
        }

        await refreshDashboard();

    } catch (error) {

        console.error(error);

        if (status) {
            status.textContent = "Unable to run simulation. Check backend.";
        }
    }
}


async function stopSimulation() {

    const status = document.getElementById("simulationStatus");

    try {

        const response = await fetch(
            `${API_BASE}/stop-simulation`,
            { method: "POST" }
        );

        if (!response.ok) {
            throw new Error("Stop failed");
        }

        simulationRunning = false;
        simulationPaused = false;

        if (status) {
            status.textContent = "Simulation stopped - normal conditions restored";
        }

        await refreshDashboard();

    } catch (error) {

        console.error(error);

        if (status) {
            status.textContent = "Unable to stop simulation.";
        }
    }
}


function pauseSimulation() {

    simulationPaused = true;

    const status = document.getElementById("simulationStatus");

    if (status) {
        status.textContent = "Simulation paused";
    }
}


function playSimulation() {

    simulationPaused = false;
    simulationRunning = true;

    const status = document.getElementById("simulationStatus");

    if (status) {
        status.textContent = "Simulation resumed";
    }
}


/* ==========================================
   REFRESH DASHBOARD
========================================== */

async function refreshDashboard() {

    await Promise.all([
        updateCityStatus(),
        updateZones(),
        updateAlerts(),
        updateAIPredictions(),
        updateAnalytics()
    ]);
}


/* ==========================================
   THEME
========================================== */

function setupTheme() {

    const themeButton = document.getElementById("themeToggle");

    if (!themeButton) return;

    themeButton.addEventListener("click", () => {

        document.body.classList.toggle("light-theme");

        const icon = themeButton.querySelector("i");

        if (icon) {
            icon.setAttribute(
                "data-lucide",
                document.body.classList.contains("light-theme")
                    ? "sun"
                    : "moon"
            );
        }

        if (typeof lucide !== "undefined") {
            lucide.createIcons();
        }
    });
}


/* ==========================================
   NAVIGATION
========================================== */

function setupNavigation() {

    const navButtons = document.querySelectorAll(".nav-button");

    navButtons.forEach(button => {

        button.addEventListener("click", () => {

            navButtons.forEach(btn => btn.classList.remove("active"));

            button.classList.add("active");

            const page = button.dataset.page;

            const status = document.getElementById("simulationStatus");

            if (status && page) {
                status.textContent = `${page.charAt(0).toUpperCase() + page.slice(1)} selected`;
            }
        });
    });
}


/* ==========================================
   EMERGENCY DETAILS
========================================== */

function setupEmergencyButton() {

    const button = document.getElementById("viewAlert");

    if (!button) return;

    button.addEventListener("click", async () => {

        const data = await fetchAPI("/city-alerts");

        if (!data || !data.alerts) return;

        const alertText = data.alerts.map(alert =>
            `${alert.title}\n${alert.message}\nZone: ${alert.zone}`
        ).join("\n\n");

        alert(alertText || "No active alerts");
    });
}


/* ==========================================
   BUTTON SETUP
========================================== */

function setupSimulationButtons() {

    const runButton = document.getElementById("runSimulation");
    const stopButton = document.getElementById("stopSimulation");
    const pauseButton = document.getElementById("pauseSimulation");
    const playButton = document.getElementById("playSimulation");

    if (runButton) {
        runButton.addEventListener("click", runSimulation);
    }

    if (stopButton) {
        stopButton.addEventListener("click", stopSimulation);
    }

    if (pauseButton) {
        pauseButton.addEventListener("click", pauseSimulation);
    }

    if (playButton) {
        playButton.addEventListener("click", playSimulation);
    }
}


/* ==========================================
   INITIALIZATION
========================================== */

document.addEventListener("DOMContentLoaded", () => {

    initializeCharts();

    setupTheme();
    setupNavigation();
    setupSimulationButtons();
    setupEmergencyButton();

    refreshDashboard();

    setInterval(() => {

        if (!simulationPaused) {
            refreshDashboard();
        }

    }, 5000);

    console.log("TwinCity AI Dashboard initialized successfully.");
});
function logoutUser() {
    sessionStorage.removeItem("access_token");
    sessionStorage.removeItem("refresh_token");
    sessionStorage.removeItem("user");

    window.location.href = "login.html";
}

async function loadSupabaseZones() {
    const token = sessionStorage.getItem("access_token");

    if (!token) {
        window.location.href = "login.html";
        return;
    }

    try {
        const response = await fetch(
            "http://127.0.0.1:8000/api/database/zones",
            {
                headers: {
                    "Authorization": `Bearer ${token}`
                }
            }
        );

        if (!response.ok) {
            throw new Error("Unable to load city zones.");
        }

        const zones = await response.json();
        console.log("Supabase City Zones:", zones);

        return zones;

    } catch (error) {
        console.error("Supabase Error:", error);
    }
}

loadSupabaseZones();

async function loadSupabaseTraffic() {
    const token = sessionStorage.getItem("access_token");

    try {
        const response = await fetch(
            "http://127.0.0.1:8000/api/database/traffic",
            {
                headers: {
                    "Authorization": `Bearer ${token}`
                }
            }
        );

        if (!response.ok) throw new Error("Traffic loading failed.");

        const records = await response.json();
        console.log("Supabase Traffic Records:", records);

        return records;
    } catch (error) {
        console.error(error);
    }
}

async function loadSupabaseAlerts() {
    const token = sessionStorage.getItem("access_token");

    try {
        const response = await fetch(
            "http://127.0.0.1:8000/api/database/alerts",
            {
                headers: {
                    "Authorization": `Bearer ${token}`
                }
            }
        );

        if (!response.ok) throw new Error("Alerts loading failed.");

        const alerts = await response.json();
        console.log("Supabase City Alerts:", alerts);

        return alerts;
    } catch (error) {
        console.error(error);
    }
}

loadSupabaseTraffic();
loadSupabaseAlerts();
