
/* ============================================
   FARMSETU WEATHER INTELLIGENCE
   API Integration and Dashboard Visualizations
============================================ */

const API_BASE = "/api/weather/";

const MONTHS = [
    "jan", "feb", "mar", "apr", "may", "jun",
    "jul", "aug", "sep", "oct", "nov", "dec"
];

const MONTH_LABELS = [
    "January", "February", "March", "April",
    "May", "June", "July", "August",
    "September", "October", "November", "December"
];

const SEASONS = ["win", "spr", "sum", "aut"];

const SEASON_LABELS = {
    win: "Winter",
    spr: "Spring",
    sum: "Summer",
    aut: "Autumn"
};

let temperatureChart = null;
let monthlyChart = null;
let seasonalChart = null;

let currentRecords = [];


/* ============================================
   DOM ELEMENTS
============================================ */

const elements = {
    totalRecords: document.getElementById("totalRecords"),
    averageTemp: document.getElementById("averageTemp"),
    minimumTemp: document.getElementById("minimumTemp"),
    maximumTemp: document.getElementById("maximumTemp"),

    startYear: document.getElementById("startYear"),
    endYear: document.getElementById("endYear"),

    parameter: document.getElementById("parameter"),
    region: document.getElementById("region"),

    applyFilters: document.getElementById("applyFilters"),
    resetFilters: document.getElementById("resetFilters")
};


/* ============================================
   API REQUEST FUNCTIONS
============================================ */

/**
 * Fetch JSON from the Django API.
 */
async function fetchJSON(url) {
    const response = await fetch(url);

    if (!response.ok) {
        throw new Error(
            `API request failed: ${response.status} ${response.statusText}`
        );
    }

    return response.json();
}


/**
 * Fetch all pages from Django REST Framework.
 *
 * DRF returns paginated responses:
 * {
 *   count: 2426,
 *   next: "...",
 *   previous: null,
 *   results: [...]
 * }
 */
async function fetchAllPages(url) {
    let records = [];
    let nextURL = url;

    while (nextURL) {
        const data = await fetchJSON(nextURL);

        if (Array.isArray(data)) {
            records.push(...data);
            break;
        }

        records.push(...(data.results || []));

        nextURL = data.next;
    }

    return records;
}


/**
 * Build URL query parameters.
 */
function buildQuery(filters) {
    const params = new URLSearchParams();

    params.set("start_year", filters.startYear);
    params.set("end_year", filters.endYear);
    params.set("parameter", filters.parameter);
    params.set("region", filters.region);

    return params.toString();
}


/* ============================================
   FILTER HANDLING
============================================ */

function getFilters() {
    const startYear = Number(elements.startYear.value);
    const endYear = Number(elements.endYear.value);

    const currentYear = new Date().getFullYear();

    if (
        !Number.isInteger(startYear) ||
        !Number.isInteger(endYear) ||
        startYear < 1884 ||
        endYear > currentYear ||
        startYear > endYear
    ) {
        throw new Error(
            `Enter a valid year range between 1884 and ${currentYear}.`
        );
    }

    return {
        startYear,
        endYear,
        parameter: elements.parameter.value,
        region: elements.region.value
    };
}


/* ============================================
   KPI CARDS
============================================ */

async function updateKPIs(filters) {
    const query = buildQuery(filters);

    const data = await fetchJSON(
        `${API_BASE}summary/?${query}`
    );

    const summary = data.summary;

    elements.totalRecords.textContent =
        Number(summary.total_records || 0).toLocaleString("en-IN");

    elements.averageTemp.textContent =
        formatTemperature(summary.average_value);

    elements.minimumTemp.textContent =
        formatTemperature(summary.minimum_value);

    elements.maximumTemp.textContent =
        formatTemperature(summary.maximum_value);
}


function formatTemperature(value) {
    if (value === null || value === undefined) {
        return "--";
    }

    const number = Number(value);

    if (!Number.isFinite(number)) {
        return "--";
    }

    return `${number.toFixed(2)}°`;
}


/* ============================================
   HISTORICAL TEMPERATURE CHART
============================================ */

function updateTemperatureChart(records) {

    const annualRecords = records
        .filter(record => record.period_type === "annual")
        .sort((a, b) => a.year - b.year);

    const labels = annualRecords.map(record => record.year);

    const values = annualRecords.map(
        record => Number(record.value)
    );

    const ctx = document
        .getElementById("temperatureChart")
        .getContext("2d");

    if (temperatureChart) {
        temperatureChart.destroy();
    }

    temperatureChart = new Chart(ctx, {
        type: "line",

        data: {
            labels,

            datasets: [{
                label: "Annual Temperature",
                data: values,

                borderColor: "#24558b",
                backgroundColor: "rgba(36, 85, 139, 0.10)",

                borderWidth: 2,
                fill: true,
                tension: 0.3,

                pointRadius: 1.5,
                pointHoverRadius: 5
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            interaction: {
                intersect: false,
                mode: "index"
            },

            plugins: {
                legend: {
                    display: true,
                    position: "top"
                },

                tooltip: {
                    callbacks: {
                        label: context =>
                            `Temperature: ${context.parsed.y.toFixed(2)}°`
                    }
                }
            },

            scales: {
                x: {
                    title: {
                        display: true,
                        text: "Year"
                    }
                },

                y: {
                    title: {
                        display: true,
                        text: "Temperature (°C)"
                    }
                }
            }
        }
    });
}


/* ============================================
   MONTHLY TEMPERATURE ANALYSIS
============================================ */

function updateMonthlyChart(records) {

    const monthlyRecords = records.filter(
        record => record.period_type === "monthly"
    );

    const monthlyValues = MONTHS.map(month => {

        const matchingRecords = monthlyRecords.filter(
            record => record.period === month
        );

        if (matchingRecords.length === 0) {
            return null;
        }

        const total = matchingRecords.reduce(
            (sum, record) => sum + Number(record.value),
            0
        );

        return Number(
            (total / matchingRecords.length).toFixed(2)
        );
    });

    const ctx = document
        .getElementById("monthlyChart")
        .getContext("2d");

    if (monthlyChart) {
        monthlyChart.destroy();
    }

    monthlyChart = new Chart(ctx, {
        type: "bar",

        data: {
            labels: MONTH_LABELS,

            datasets: [{
                label: "Average Monthly Temperature",
                data: monthlyValues,

                backgroundColor: "#35a6a0",
                borderRadius: 5
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            plugins: {
                legend: {
                    display: false
                }
            },

            scales: {
                y: {
                    title: {
                        display: true,
                        text: "Temperature (°C)"
                    }
                }
            }
        }
    });
}


/* ============================================
   SEASONAL TEMPERATURE ANALYSIS
============================================ */

function updateSeasonalChart(records) {

    const seasonalRecords = records.filter(
        record => record.period_type === "seasonal"
    );

    const seasonalValues = SEASONS.map(season => {

        const matchingRecords = seasonalRecords.filter(
            record => record.period === season
        );

        if (matchingRecords.length === 0) {
            return null;
        }

        const total = matchingRecords.reduce(
            (sum, record) => sum + Number(record.value),
            0
        );

        return Number(
            (total / matchingRecords.length).toFixed(2)
        );
    });

    const ctx = document
        .getElementById("seasonalChart")
        .getContext("2d");

    if (seasonalChart) {
        seasonalChart.destroy();
    }

    seasonalChart = new Chart(ctx, {
        type: "bar",

        data: {
            labels: SEASONS.map(
                season => SEASON_LABELS[season]
            ),

            datasets: [{
                label: "Average Seasonal Temperature",
                data: seasonalValues,

                backgroundColor: [
                    "#4776a8",
                    "#35a6a0",
                    "#e6a23c",
                    "#d97757"
                ],

                borderRadius: 5
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            plugins: {
                legend: {
                    display: false
                }
            },

            scales: {
                y: {
                    title: {
                        display: true,
                        text: "Temperature (°C)"
                    }
                }
            }
        }
    });
}


/* ============================================
   DASHBOARD REFRESH
============================================ */

async function loadDashboard() {

    try {
        elements.applyFilters.disabled = true;
        elements.applyFilters.textContent = "Loading...";

        const filters = getFilters();

        const query = buildQuery(filters);

        // Fetch all filtered records, including all pages.
        const records = await fetchAllPages(
            `${API_BASE}?${query}`
        );

        currentRecords = records;

        // Update KPI cards.
        await updateKPIs(filters);

        // Update all charts.
        updateTemperatureChart(records);
        updateMonthlyChart(records);
        updateSeasonalChart(records);

        console.log(
            `Dashboard updated successfully: ${records.length} records`
        );

    } catch (error) {

        console.error("Dashboard error:", error);

        alert(
            `Unable to load dashboard data.\n${error.message}`
        );

    } finally {

        elements.applyFilters.disabled = false;
        elements.applyFilters.textContent = "Apply Filters";
    }
}


/* ============================================
   EVENT LISTENERS
============================================ */

elements.applyFilters.addEventListener(
    "click",
    loadDashboard
);


elements.resetFilters.addEventListener(
    "click",
    () => {

        elements.startYear.value = 1884;
        elements.endYear.value = 2026;

        elements.parameter.value = "Tmax";
        elements.region.value = "UK";

        loadDashboard();
    }
);


/* ============================================
   INITIALIZE DASHBOARD
============================================ */

document.addEventListener("DOMContentLoaded", () => {
    loadDashboard();
});
