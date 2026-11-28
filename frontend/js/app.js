
/* =========================================================
   UK CLIMATE INTELLIGENCE
   Dynamic API Integration and Dashboard Visualizations
========================================================= */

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


/* =========================================================
   APPLICATION STATE
========================================================= */

let temperatureChart = null;
let monthlyChart = null;
let seasonalChart = null;

let currentRecords = [];
let metadata = null;
let selectedDataset = null;


/* =========================================================
   DOM ELEMENTS
========================================================= */

const elements = {
    totalRecords: document.getElementById("totalRecords"),
    averageTemp: document.getElementById("averageTemp"),
    minimumTemp: document.getElementById("minimumTemp"),
    maximumTemp: document.getElementById("maximumTemp"),

    averageLabel: document.getElementById("averageLabel"),
    minimumLabel: document.getElementById("minimumLabel"),
    maximumLabel: document.getElementById("maximumLabel"),

    unitsNote: document.getElementById("unitsNote"),

    observationPeriod: document.getElementById("observationPeriod"),

    annualHeading: document.getElementById("annualHeading"),
    annualDescription: document.getElementById("annualDescription"),
    annualChartUnit: document.getElementById("annualChartUnit"),
    annualChartTitle: document.getElementById("annualChartTitle"),

    monthlyDescription: document.getElementById("monthlyDescription"),
    seasonalDescription: document.getElementById("seasonalDescription"),

    startYear: document.getElementById("startYear"),
    endYear: document.getElementById("endYear"),

    parameter: document.getElementById("parameter"),
    region: document.getElementById("region"),

    applyFilters: document.getElementById("applyFilters"),
    resetFilters: document.getElementById("resetFilters")
};


/* =========================================================
   API REQUEST FUNCTIONS
========================================================= */

async function fetchJSON(url) {
    const response = await fetch(url);

    if (!response.ok) {
        throw new Error(
            `API request failed: ${response.status} ${response.statusText}`
        );
    }

    return response.json();
}


async function fetchAllPages(url) {
    const records = [];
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


function buildQuery(filters) {
    const params = new URLSearchParams();

    params.set("start_year", filters.startYear);
    params.set("end_year", filters.endYear);
    params.set("parameter", filters.parameter);
    params.set("region", filters.region);

    return params.toString();
}


/* =========================================================
   METADATA AND DATASET SELECTION
========================================================= */

async function loadMetadata() {
    metadata = await fetchJSON(`${API_BASE}metadata/`);

    if (
        !metadata ||
        !Array.isArray(metadata.parameters) ||
        !Array.isArray(metadata.combinations) ||
        metadata.combinations.length === 0
    ) {
        throw new Error("No climate datasets are currently available.");
    }

    populateParameterOptions();

    const firstDataset = metadata.combinations[0];

    elements.parameter.value = firstDataset.parameter;

    updateRegionOptions();

    elements.region.value = firstDataset.region;

    updateYearRange();

    selectedDataset = getSelectedDataset();

    updateDashboardLabels();
}


function populateParameterOptions() {
    elements.parameter.innerHTML = "";

    metadata.parameters.forEach(parameter => {
        const option = document.createElement("option");

        option.value = parameter.code;
        option.textContent = parameter.label;

        elements.parameter.appendChild(option);
    });
}


function updateRegionOptions() {
    const parameter = elements.parameter.value;

    const availableRegions = metadata.combinations.filter(
        item => item.parameter === parameter
    );

    const previousRegion = elements.region.value;

    elements.region.innerHTML = "";

    const addedRegions = new Set();

    availableRegions.forEach(dataset => {
        if (addedRegions.has(dataset.region)) {
            return;
        }

        const option = document.createElement("option");

        option.value = dataset.region;
        option.textContent = dataset.region_label;

        elements.region.appendChild(option);

        addedRegions.add(dataset.region);
    });

    if (addedRegions.has(previousRegion)) {
        elements.region.value = previousRegion;
    } else if (availableRegions.length > 0) {
        elements.region.value = availableRegions[0].region;
    }
}


function getSelectedDataset() {
    if (!metadata) {
        return null;
    }

    return metadata.combinations.find(
        item =>
            item.parameter === elements.parameter.value &&
            item.region === elements.region.value
    ) || null;
}


/* =========================================================
   DYNAMIC YEAR RANGE
========================================================= */

function updateYearRange() {
    const dataset = getSelectedDataset();

    if (!dataset) {
        return;
    }

    const minYear = Number(dataset.year_range.min);
    const maxYear = Number(dataset.year_range.max);

    elements.startYear.min = minYear;
    elements.startYear.max = maxYear;

    elements.endYear.min = minYear;
    elements.endYear.max = maxYear;

    // Default to the complete available historical range.
    elements.startYear.value = minYear;
    elements.endYear.value = maxYear;

    selectedDataset = dataset;
}


/* =========================================================
   DYNAMIC DASHBOARD LABELS AND UNITS
========================================================= */

function updateDashboardLabels() {
    const dataset = getSelectedDataset();

    if (!dataset) {
        return;
    }

    selectedDataset = dataset;

    const parameterLabel = dataset.parameter_label;
    const unit = dataset.unit || "units";

    elements.averageLabel.textContent =
        `Average ${parameterLabel.toLowerCase()}`;

    elements.minimumLabel.textContent =
        `Minimum ${parameterLabel.toLowerCase()}`;

    elements.maximumLabel.textContent =
        `Maximum ${parameterLabel.toLowerCase()}`;

    elements.unitsNote.textContent =
        `Values in ${unit}`;

    elements.annualHeading.textContent =
        `Annual ${parameterLabel.toLowerCase()} trends`;

    elements.annualDescription.textContent =
        `Annual ${parameterLabel.toLowerCase()} observations over time.`;

    elements.annualChartTitle.textContent =
        `Annual ${parameterLabel.toLowerCase()} progression`;

    elements.annualChartUnit.textContent = unit;

    elements.monthlyDescription.textContent =
        `Monthly ${parameterLabel.toLowerCase()} observations across the calendar year.`;

    elements.seasonalDescription.textContent =
        `Seasonal ${parameterLabel.toLowerCase()} observations across the four seasons.`;

    elements.observationPeriod.textContent =
        `${dataset.year_range.min} – ${dataset.year_range.max}`;
}


function getUnit() {
    return selectedDataset?.unit || "";
}


function getParameterLabel() {
    return selectedDataset?.parameter_label || "Climate observation";
}


function formatValue(value) {
    if (value === null || value === undefined) {
        return "--";
    }

    const number = Number(value);

    if (!Number.isFinite(number)) {
        return "--";
    }

    return `${number.toFixed(2)} ${getUnit()}`.trim();
}


/* =========================================================
   FILTER VALIDATION
========================================================= */

function getFilters() {
    const startYear = Number(elements.startYear.value);
    const endYear = Number(elements.endYear.value);

    const dataset = getSelectedDataset();

    if (!dataset) {
        throw new Error("Please select a valid parameter and region.");
    }

    const minYear = Number(dataset.year_range.min);
    const maxYear = Number(dataset.year_range.max);

    if (
        !Number.isInteger(startYear) ||
        !Number.isInteger(endYear) ||
        startYear < minYear ||
        endYear > maxYear ||
        startYear > endYear
    ) {
        throw new Error(
            `Enter a valid year range between ${minYear} and ${maxYear}.`
        );
    }

    return {
        startYear,
        endYear,
        parameter: elements.parameter.value,
        region: elements.region.value
    };
}


/* =========================================================
   KPI CARDS
========================================================= */

async function updateKPIs(filters, records) {
    const params = new URLSearchParams(buildQuery(filters));

    // Statistical KPIs use annual observations only.
    params.set("period_type", "annual");

    const data = await fetchJSON(
        `${API_BASE}summary/?${params.toString()}`
    );

    const summary = data.summary;

    // Count all monthly, seasonal and annual observations.
    elements.totalRecords.textContent =
        Number(records.length).toLocaleString("en-IN");

    elements.averageTemp.textContent =
        formatValue(summary.average_value);

    elements.minimumTemp.textContent =
        formatValue(summary.minimum_value);

    elements.maximumTemp.textContent =
        formatValue(summary.maximum_value);
}


/* =========================================================
   SHARED CHART OPTIONS
========================================================= */

function getChartBaseOptions() {
    return {
        responsive: true,
        maintainAspectRatio: false,

        plugins: {
            legend: {
                display: false
            },

            tooltip: {
                callbacks: {
                    label: context => {
                        const value = context.parsed.y;

                        return `${getParameterLabel()}: ${value.toFixed(2)} ${getUnit()}`;
                    }
                }
            }
        },

        scales: {
            y: {
                title: {
                    display: true,
                    text: `${getParameterLabel()} (${getUnit()})`
                }
            }
        }
    };
}


/* =========================================================
   ANNUAL CLIMATE TREND
========================================================= */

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
                label: `Annual ${getParameterLabel()}`,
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
            ...getChartBaseOptions(),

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
                            `${getParameterLabel()}: ${context.parsed.y.toFixed(2)} ${getUnit()}`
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
                        text: `${getParameterLabel()} (${getUnit()})`
                    }
                }
            }
        }
    });
}


/* =========================================================
   MONTHLY CLIMATE ANALYSIS
========================================================= */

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
                label: `Average Monthly ${getParameterLabel()}`,
                data: monthlyValues,

                backgroundColor: "#35a6a0",
                borderRadius: 5
            }]
        },

        options: {
            ...getChartBaseOptions(),

            scales: {
                x: {
                    title: {
                        display: true,
                        text: "Month"
                    }
                },

                y: {
                    title: {
                        display: true,
                        text: `${getParameterLabel()} (${getUnit()})`
                    }
                }
            }
        }
    });
}


/* =========================================================
   SEASONAL CLIMATE ANALYSIS
========================================================= */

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
                label: `Average Seasonal ${getParameterLabel()}`,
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
            ...getChartBaseOptions(),

            scales: {
                x: {
                    title: {
                        display: true,
                        text: "Season"
                    }
                },

                y: {
                    title: {
                        display: true,
                        text: `${getParameterLabel()} (${getUnit()})`
                    }
                }
            }
        }
    });
}


/* =========================================================
   DASHBOARD REFRESH
========================================================= */

async function loadDashboard() {
    try {
        elements.applyFilters.disabled = true;
        elements.applyFilters.textContent = "Loading...";

        const filters = getFilters();

        selectedDataset = getSelectedDataset();

        updateDashboardLabels();

        const query = buildQuery(filters);

        // Retrieve every page of filtered observations.
        const records = await fetchAllPages(
            `${API_BASE}?${query}`
        );

        currentRecords = records;

        // Update KPIs using all records for the count.
        // Annual records are used for statistical summaries.
        await updateKPIs(filters, records);

        // Update visualizations.
        updateTemperatureChart(records);
        updateMonthlyChart(records);
        updateSeasonalChart(records);

        console.log(
            `Dashboard updated successfully: ${records.length} records`,
            filters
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


/* =========================================================
   EVENT LISTENERS
========================================================= */

elements.applyFilters.addEventListener(
    "click",
    loadDashboard
);


elements.parameter.addEventListener(
    "change",
    () => {
        updateRegionOptions();
        updateYearRange();

        selectedDataset = getSelectedDataset();

        updateDashboardLabels();

        loadDashboard();
    }
);


elements.region.addEventListener(
    "change",
    () => {
        updateYearRange();

        selectedDataset = getSelectedDataset();

        updateDashboardLabels();

        loadDashboard();
    }
);


elements.resetFilters.addEventListener(
    "click",
    () => {
        const firstDataset = metadata.combinations[0];

        elements.parameter.value = firstDataset.parameter;

        updateRegionOptions();

        elements.region.value = firstDataset.region;

        updateYearRange();

        selectedDataset = getSelectedDataset();

        updateDashboardLabels();

        loadDashboard();
    }
);


/* =========================================================
   INITIALIZE DASHBOARD
========================================================= */

document.addEventListener("DOMContentLoaded", async () => {
    try {
        await loadMetadata();
        await loadDashboard();

    } catch (error) {
        console.error("Initialization error:", error);

        alert(
            `Unable to initialize the climate dashboard.\n${error.message}`
        );
    }
});
