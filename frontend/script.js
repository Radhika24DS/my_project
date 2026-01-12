// Update display values on slide
document.getElementById('temp').oninput = function () { document.getElementById('tempVal').textContent = this.value + '°C'; }
document.getElementById('humidity').oninput = function () { document.getElementById('humVal').textContent = this.value + '%'; }
document.getElementById('wind').oninput = function () { document.getElementById('windVal').textContent = this.value + ' kph'; }
document.getElementById('uv').oninput = function () { document.getElementById('uvVal').textContent = this.value; }

// Prediction Logic
document.getElementById('predictForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const data = {
        temperature_celsius: parseFloat(document.getElementById('temp').value),
        humidity: parseFloat(document.getElementById('humidity').value),
        wind_kph: parseFloat(document.getElementById('wind').value),
        uv_index: parseFloat(document.getElementById('uv').value)
    };

    const btn = document.querySelector('.analyze-btn');
    const originalText = btn.innerHTML;
    btn.innerHTML = 'Analyzing...';
    btn.disabled = true;

    try {
        const response = await fetch('http://localhost:8000/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        if (!response.ok) throw new Error('API request failed');

        const result = await response.json();

        // Update UI
        const resultCard = document.getElementById('resultCard');
        resultCard.classList.remove('hidden');

        const riskCircle = document.getElementById('riskCircle');
        const riskLabel = document.getElementById('riskLabel');

        // Reset classes
        riskCircle.className = 'risk-circle';

        // Add new class
        riskCircle.classList.add(result.risk_level);
        riskLabel.textContent = result.risk_level;

        // Find max probability
        const probs = result.probability;
        const maxProb = Math.max(probs.Low, probs.Moderate, probs.Extreme);

        document.getElementById('probVal').textContent = (maxProb * 100).toFixed(1) + '%';
        document.getElementById('heatIndex').textContent = result.heat_index + '°C';

    } catch (error) {
        alert('Analysis failed: ' + error.message);
    } finally {
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
});

// Analytics Logic
async function loadAnalytics() {
    try {
        const response = await fetch('http://localhost:8000/analytics');
        if (!response.ok) return; // Silent fail or log

        const data = await response.json();
        renderCharts(data);
    } catch (e) {
        console.error("Failed to load analytics:", e);
    }
}

function renderCharts(data) {
    // Risk Chart
    const riskCtx = document.getElementById('riskChart').getContext('2d');
    new Chart(riskCtx, {
        type: 'doughnut',
        data: {
            labels: Object.keys(data.risk_distribution),
            datasets: [{
                data: Object.values(data.risk_distribution),
                backgroundColor: ['#10b981', '#f59e0b', '#ef4444'],
                borderWidth: 0
            }]
        },
        options: {
            plugins: {
                legend: { position: 'bottom', labels: { color: '#475569' } }
            }
        }
    });

    // Temp Trend Chart
    const tempCtx = document.getElementById('tempChart').getContext('2d');
    new Chart(tempCtx, {
        type: 'line',
        data: {
            labels: data.historical_trend.labels,
            datasets: [{
                label: 'Avg Temperature (°C)',
                data: data.historical_trend.values,
                borderColor: '#3b82f6',
                backgroundColor: 'rgba(59, 130, 246, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    grid: { color: '#cbd5e1' },
                    ticks: { color: '#475569' },
                    title: { display: true, text: 'Temperature (°C)', color: '#475569' }
                },
                x: {
                    grid: { display: false },
                    ticks: { color: '#475569', maxTicksLimit: 10 }
                }
            },
            plugins: {
                legend: { display: false },
                tooltip: {
                    mode: 'index',
                    intersect: false
                }
            }
        }
    });

    // Render Map
    if (data.state_wise_stats) {
        renderIndiaMap(data.state_wise_stats.all_states);
        renderTopStates(data.state_wise_stats.top_hotspots);
    }
}



async function renderIndiaMap(stateData) {
    // Fetch India GeoJSON
    // Using a reliable source for India States
    const geoUrl = "https://gist.githubusercontent.com/radhikadshet/a739d25c-3c7f-4329/raw/india_states.json";
    // Wait, I should not make up a URL. Use a public one.
    // Recommended: https://raw.githubusercontent.com/geohacker/india/master/state/india_telengana.geojson

    try {
        const geoResponse = await fetch('https://raw.githubusercontent.com/geohacker/india/master/state/india_telengana.geojson');
        const geoJson = await geoResponse.json();

        const regions = stateData.map(d => d.state);
        const temps = stateData.map(d => d.temperature_celsius);

        const data = [{
            type: 'choropleth',
            locationmode: 'geojson-id',
            featureidkey: 'properties.NAME_1', // This key typically holds state name in this geojson
            locations: regions,
            z: temps,
            geojson: geoJson,
            colorscale: 'RdOrYl',
            reversescale: true, // Red is hot
            marker: {
                line: {
                    color: 'white',
                    width: 0.5
                }
            },
            colorbar: {
                title: 'Avg Temp (°C)',
                titleside: 'right'
            }
        }];

        const layout = {
            geo: {
                fitbounds: "locations", // Auto-fit to India states
                visible: false,
                projection: { type: 'mercator' }
            },
            margin: { t: 30, b: 30, l: 30, r: 30 }, // Add margin
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)',
            dragmode: 'pan' // Default to pan
        };

        const config = {
            scrollZoom: true,
            displayModeBar: true,
            responsive: true
        };

        Plotly.newPlot('indiaMap', data, layout, config);

    } catch (e) {
        console.error("Map render failed", e);
        document.getElementById('indiaMap').innerHTML = "<p style='text-align:center; padding:2rem;'>Map data unavailable</p>";
    }
}

function renderTopStates(topData) {
    const ctx = document.getElementById('topStatesChart').getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: topData.map(d => d.state),
            datasets: [{
                label: 'Avg Temp (°C)',
                data: topData.map(d => d.temperature_celsius),
                backgroundColor: 'rgba(239, 68, 68, 0.8)',
                borderColor: '#ef4444',
                borderWidth: 1,
                borderRadius: 6,
                barThickness: 40
            }]
        },
        options: {
            indexAxis: 'y', // Horizontal bar
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    grid: { display: false },
                    ticks: { color: '#475569' }
                },
                y: {
                    grid: { display: false },
                    ticks: { color: '#475569' }
                }
            },
            plugins: { legend: { display: false } }
        }
    });


}

// Load analytics on page load
loadAnalytics();
