// Map Initialization
let map = L.map('map').setView([17.3850, 78.4867], 6); // Centered at Hyderabad

// Add dark themed map tiles (CartoDB Dark Matter)
L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OSM</a> contributors',
    maxZoom: 19
}).addTo(map);

// City Coordinates Dictionary
const cityCoords = {
    "Hyderabad": [17.3850, 78.4867],
    "Chennai": [13.0827, 80.2707],
    "Bangalore": [12.9716, 77.5946],
    "Mumbai": [19.0760, 72.8777],
    "Pune": [18.5204, 73.8567],
    "Vijayawada": [16.5062, 80.6480],
    "Visakhapatnam": [17.6868, 83.2185],
    "Warangal": [17.9689, 79.5941],
    "Nagpur": [21.1458, 79.0882],
    "Delhi": [28.7041, 77.1025],
    "Kolkata": [22.5726, 88.3639],
    "Kochi": [9.9312, 76.2673],
    "Goa": [15.2993, 74.1240],
    "Trivandrum": [8.5241, 76.9366],
    "Bhubaneswar": [20.2961, 85.8245],
    "Ahmedabad": [23.0225, 72.5714]
};

// Map Layer group for dynamic updates
let routeLayer = L.featureGroup().addTo(map);

// Set default date and time
document.getElementById('date').valueAsDate = new Date();
let now = new Date();
let hour = ("0" + now.getHours()).slice(-2);
let min = ("0" + now.getMinutes()).slice(-2);
document.getElementById('time').value = `${hour}:${min}`;


// Chart instances
let predictionChartInstance = null;
let pastDataChartInstance = null;

// Theming for charts
Chart.defaults.color = '#94a3b8';
Chart.defaults.font.family = "'Inter', sans-serif";

function getLevelColor(level) {
    level = level.toLowerCase();
    if (level === 'low') return '#10b981';
    if (level === 'medium') return '#f59e0b';
    return '#ef4444';
}

// --- Toast Notification System ---
function showToast(title, message, type = 'error') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    
    const icon = type === 'error' ? '⚠️' : '✅';
    
    toast.innerHTML = `
        <div class="toast-icon">${icon}</div>
        <div class="toast-content">
            <div class="toast-title">${title}</div>
            <div class="toast-message">${message}</div>
        </div>
    `;
    
    container.appendChild(toast);
    
    // Auto remove after 4 seconds
    setTimeout(() => {
        toast.classList.add('removing');
        toast.addEventListener('animationend', () => {
            if (toast.parentNode === container) {
                container.removeChild(toast);
            }
        });
    }, 4000);
}

// --- Skeleton Loaders ---
function toggleSkeletons(show) {
    const wrappers = document.querySelectorAll('.chart-wrapper');
    wrappers.forEach(wrapper => {
        if (show) {
            // Hide canvas, show skeleton
            const canvas = wrapper.querySelector('canvas');
            if (canvas) canvas.style.opacity = '0';
            
            if (!wrapper.querySelector('.skeleton')) {
                const skeleton = document.createElement('div');
                skeleton.className = 'skeleton';
                wrapper.appendChild(skeleton);
            }
        } else {
            // Remove skeleton, show canvas
            const skeleton = wrapper.querySelector('.skeleton');
            if (skeleton) skeleton.remove();
            const canvas = wrapper.querySelector('canvas');
            if (canvas) canvas.style.opacity = '1';
        }
    });
}


document.getElementById('prediction-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const source = document.getElementById('source').value;
    const dest = document.getElementById('destination').value;
    const date = document.getElementById('date').value;
    const time = document.getElementById('time').value;

    // Client-side Validation
    if (source === dest) {
        showToast('Invalid Route', 'Source and destination cities cannot be the same.', 'error');
        return;
    }

    // UI Loading state
    const btn = document.getElementById('predict-btn');
    const loader = document.getElementById('btn-loader');
    const btnText = btn.querySelector('span');
    const resultCard = document.getElementById('result-card');
    
    btn.disabled = true;
    loader.style.display = 'block';
    btnText.style.opacity = '0.5';
    toggleSkeletons(true);

    const formData = new FormData();
    formData.append("source", source);
    formData.append("destination", dest);
    formData.append("date", date);
    formData.append("time", time);

    try {
        // Update Map
        updateMap(source, dest);

        // API Calls concurrently
        const [predictRes, dayGraphRes, pastDataRes] = await Promise.all([
            fetch("/predict", { method: "POST", body: formData }),
            fetch("/predict_day_graph", { method: "POST", body: formData }),
            fetch("/past_data", { method: "POST", body: formData })
        ]);

        const predictData = await predictRes.json();
        const dayGraphData = await dayGraphRes.json();
        const pastDataData = await pastDataRes.json();

        // Check if main prediction failed
        if (!predictRes.ok || predictData.error) {
            throw new Error(predictData.error || 'Failed to fetch predictions');
        }

        // Update Exact Prediction Card
        resultCard.style.display = 'block';
        document.getElementById('res-time').innerText = time;
        document.getElementById('res-vehicles').innerText = predictData.vehicles;
        
        const levelEl = document.getElementById('res-level');
        const levelText = levelEl.querySelector('.status-text');
        
        levelEl.className = `traffic-status status-${predictData.level.toLowerCase()}`;
        levelText.innerText = `${predictData.level} Traffic`;

        // Update Charts
        if (!dayGraphData.error) {
            renderPredictionChart(dayGraphData.hours, dayGraphData.traffic);
        }

        if (!pastDataData.error) {
            renderPastDataChart(pastDataData.hours, pastDataData.vehicles, pastDataData.accidents);
        } else {
             renderPastDataChart([], [], []); // clear
        }
        
        showToast('Success', 'Route analyzed successfully!', 'success');

    } catch (err) {
        console.error(err);
        showToast('Analysis Failed', err.message || 'An unexpected error occurred.', 'error');
        resultCard.style.display = 'none';
        
        if (predictionChartInstance) predictionChartInstance.destroy();
        if (pastDataChartInstance) pastDataChartInstance.destroy();
        
    } finally {
        btn.disabled = false;
        loader.style.display = 'none';
        btnText.style.opacity = '1';
        toggleSkeletons(false);
    }
});


function updateMap(sourceCity, destCity) {
    routeLayer.clearLayers();

    const p1 = cityCoords[sourceCity];
    const p2 = cityCoords[destCity];

    if (!p1 || !p2) return;

    // Add markers
    const sourceMarker = L.circleMarker(p1, {
        radius: 8, fillColor: '#3b82f6', color: '#fff', weight: 2, fillOpacity: 1
    }).bindPopup(`<b>Source:</b> ${sourceCity}`).addTo(routeLayer);

    const destMarker = L.circleMarker(p2, {
        radius: 8, fillColor: '#ef4444', color: '#fff', weight: 2, fillOpacity: 1
    }).bindPopup(`<b>Destination:</b> ${destCity}`).addTo(routeLayer);

    // Add glowing line effect via multiple lines
    const coords = [p1, p2];
    
    L.polyline(coords, { color: '#ffffff', weight: 6, opacity: 0.2 }).addTo(routeLayer);
    L.polyline(coords, { color: '#3b82f6', weight: 3, opacity: 0.8, dashArray: '10, 10' }).addTo(routeLayer);

    // Fit map bounds smoothly
    map.flyToBounds(routeLayer.getBounds(), { padding: [50, 50], duration: 1.5 });
}


function renderPredictionChart(hours, trafficData) {
    const ctx = document.getElementById('predictionChart').getContext('2d');
    
    if (predictionChartInstance) {
        predictionChartInstance.destroy();
    }

    // Gradient fill
    const gradient = ctx.createLinearGradient(0, 0, 0, 300);
    gradient.addColorStop(0, 'rgba(59, 130, 246, 0.5)');
    gradient.addColorStop(1, 'rgba(59, 130, 246, 0.0)');

    predictionChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: hours.map(h => `${h}:00`),
            datasets: [{
                label: 'Predicted Vehicles',
                data: trafficData,
                borderColor: '#3b82f6',
                backgroundColor: gradient,
                borderWidth: 3,
                tension: 0.4,
                fill: true,
                pointBackgroundColor: '#0b0f19',
                pointBorderColor: '#3b82f6',
                pointBorderWidth: 2,
                pointRadius: 4,
                pointHoverRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: 'rgba(30, 41, 59, 0.9)',
                    titleColor: '#fff',
                    bodyColor: '#e2e8f0',
                    padding: 12,
                    borderColor: 'rgba(255,255,255,0.1)',
                    borderWidth: 1
                }
            },
            scales: {
                y: {
                    grid: { color: 'rgba(255, 255, 255, 0.05)' },
                    beginAtZero: true
                },
                x: {
                    grid: { display: false }
                }
            }
        }
    });
}


function renderPastDataChart(hours, vehicles, accidents) {
    const ctx = document.getElementById('pastDataChart').getContext('2d');
    
    if (pastDataChartInstance) {
        pastDataChartInstance.destroy();
    }

    pastDataChartInstance = new Chart(ctx, {
        type: 'bar', // Mixed chart
        data: {
            labels: hours.map(h => `${h}:00`),
            datasets: [
                {
                    type: 'bar',
                    label: 'Past Vehicle Volume',
                    data: vehicles,
                    backgroundColor: 'rgba(139, 92, 246, 0.6)',
                    borderColor: '#8b5cf6',
                    borderWidth: 1,
                    borderRadius: 4,
                    yAxisID: 'y'
                },
                {
                    type: 'line',
                    label: 'Accidents Recorded',
                    data: accidents,
                    borderColor: '#ef4444',
                    backgroundColor: '#ef4444',
                    borderWidth: 3,
                    tension: 0.3,
                    pointRadius: 5,
                    yAxisID: 'y1'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                mode: 'index',
                intersect: false,
            },
            plugins: {
                legend: {
                    position: 'top',
                    labels: { boxWidth: 15, usePointStyle: true }
                },
                tooltip: {
                    backgroundColor: 'rgba(30, 41, 59, 0.9)'
                }
            },
            scales: {
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    title: { display: true, text: 'Vehicles' },
                    grid: { color: 'rgba(255, 255, 255, 0.05)' }
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    title: { display: true, text: 'Accidents', color: '#ef4444' },
                    grid: { drawOnChartArea: false },
                    min: 0,
                    ticks: { stepSize: 1 } // Accidents usually low ints
                },
                x: {
                    grid: { display: false }
                }
            }
        }
    });
}
