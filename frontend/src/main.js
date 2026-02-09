import './style.css';
import * as Cesium from 'cesium';
import { initAuth } from './auth';
import { generateSchedule, checkWeatherConflict } from './calendarService';

// Initialize Auth
initAuth().then(user => {
  console.log("Auth Initialized. User:", user.uid);
  const statusDiv = document.createElement('div');
  statusDiv.style.position = 'absolute';
  statusDiv.style.top = '10px';
  statusDiv.style.left = '10px';
  statusDiv.style.color = 'white';
  statusDiv.style.background = 'rgba(0,0,0,0.5)';
  statusDiv.style.padding = '5px 10px';
  statusDiv.style.borderRadius = '5px';
  statusDiv.style.zIndex = '1000';
  statusDiv.textContent = `👤 Guest: ${user.uid.slice(0, 5)}...`;
  document.body.appendChild(statusDiv);
});

// ========================================
// NEW Calendar Logic (Grid-based)
// ========================================

const calendarPanel = document.getElementById('calendar-panel');
const calendarToggleBtn = document.getElementById('calendar-toggle-btn');
const closeCalendarBtn = document.getElementById('close-calendar');
const generateBtn = document.getElementById('generate-calendar-btn');
const calendarDaysContainer = document.getElementById('calendar-days');
const monthYearDisplay = document.getElementById('current-month-year');
const prevMonthBtn = document.getElementById('prev-month');
const nextMonthBtn = document.getElementById('next-month');

let currentDisplayMonth = new Date();
let sowingDate = null;
let cropTotalDays = 120;
let currentSchedule = [];

// Task icons for different activities
const TASK_ICONS = {
  'Sow': '🌱',
  'Apply': '💧',
  'fertilizer': '🌾',
  'Irrigation': '💧',
  'Spray': '🧪',
  'Harvest': '🌾',
  'Monitor': '👁️',
  'Drain': '🚿'
};

calendarToggleBtn.addEventListener('click', () => {
  calendarPanel.classList.toggle('hidden');
  if (!calendarPanel.classList.contains('hidden')) {
    renderCalendarGrid();
  }
});

closeCalendarBtn.addEventListener('click', () => {
  calendarPanel.classList.add('hidden');
});

prevMonthBtn.addEventListener('click', () => {
  currentDisplayMonth.setMonth(currentDisplayMonth.getMonth() - 1);
  renderCalendarGrid();
});

nextMonthBtn.addEventListener('click', () => {
  currentDisplayMonth.setMonth(currentDisplayMonth.getMonth() + 1);
  renderCalendarGrid();
});

generateBtn.addEventListener('click', async () => {
  console.log("Generate button clicked");
  // alert("Debug: Generate button clicked!"); // Uncomment if needed for visual confirmation

  const cropSelect = document.getElementById('crop-select');
  const dateInput = document.getElementById('sowing-date');

  if (!cropSelect || !dateInput) {
    console.error("Critical Error: Elements not found");
    alert("Error: Crop select or Date input not found in DOM");
    return;
  }

  const crop = cropSelect.value;
  const dateStr = dateInput.value;

  console.log(`Selected: ${crop}, Date: ${dateStr}`);

  if (!dateStr) {
    alert("Please select a sowing date");
    return;
  }

  sowingDate = new Date(dateStr);
  currentSchedule = generateSchedule(crop, dateStr);

  // Calculate current growth stage based on days since sowing
  const today = new Date();
  const daysSinceSowing = Math.floor((today - sowingDate) / (1000 * 60 * 60 * 24));
  const currentTask = currentSchedule.find(t => {
    const taskDate = new Date(t.date);
    return taskDate >= today;
  });
  const currentStage = currentTask?.stage || 'Vegetative';

  // Update header
  document.getElementById('calendar-crop-name').textContent = crop;
  updateProgress();
  renderCalendarGrid();
  renderTodaysTasks();

  // Fetch AI Recommendations
  fetchAndDisplayRecommendations(crop, currentStage);
});

async function fetchAndDisplayRecommendations(crop, stage) {
  const recIrrigation = document.getElementById('rec-irrigation');
  const recPesticide = document.getElementById('rec-pesticide');
  const recFertilizer = document.getElementById('rec-fertilizer');

  // Show loading state
  recIrrigation.textContent = 'Loading...';
  recPesticide.textContent = 'Loading...';
  recFertilizer.textContent = 'Loading...';

  try {
    // Use a default location (can be enhanced to use user's selected location)
    const lat = 19.0760; // Mumbai (default)
    const lon = 72.8777;

    const response = await fetch(`http://localhost:8000/api/recommendations?lat=${lat}&lon=${lon}&crop=${crop}&stage=${stage}`);

    if (!response.ok) throw new Error('Failed to fetch recommendations');

    const data = await response.json();
    const recommendations = data.recommendations;

    // Update Irrigation
    if (recommendations.irrigation) {
      const irr = recommendations.irrigation;
      const urgencyClass = irr.urgency === 'Critical' ? 'rec-urgency-critical' :
        irr.urgency === 'Moderate' ? 'rec-urgency-moderate' : 'rec-urgency-low';
      recIrrigation.innerHTML = `<span class="${urgencyClass}">${irr.urgency}:</span> ${irr.recommendation}`;
    }

    // Update Pesticide
    if (recommendations.pesticides && recommendations.pesticides.length > 0) {
      const pest = recommendations.pesticides[0];
      recPesticide.innerHTML = `<strong>${pest.product}</strong> - ${pest.dosage}. ${pest.timing}`;
    } else {
      recPesticide.textContent = 'No immediate pesticide action needed.';
    }

    // Update Fertilizer
    if (recommendations.fertilizer) {
      const fert = recommendations.fertilizer;
      recFertilizer.innerHTML = `<strong>${fert.npk_formula}</strong> - ${fert.quantity} (${fert.method})`;
    }

  } catch (error) {
    console.error('Error fetching recommendations:', error);
    recIrrigation.textContent = 'Could not load. Check backend.';
    recPesticide.textContent = '--';
    recFertilizer.textContent = '--';
  }
}

function updateProgress() {
  if (!sowingDate) return;

  const today = new Date();
  const daysSinceSowing = Math.floor((today - sowingDate) / (1000 * 60 * 60 * 24));
  const progress = Math.min(100, Math.max(0, (daysSinceSowing / cropTotalDays) * 100));

  document.getElementById('crop-current-day').textContent = Math.max(0, daysSinceSowing);
  document.getElementById('crop-total-days').textContent = cropTotalDays;
  document.getElementById('crop-progress-bar').style.width = progress + '%';
  document.getElementById('crop-progress-text').textContent = Math.round(progress) + '%';
  document.getElementById('today-marker').style.left = progress + '%';
}

function renderCalendarGrid() {
  const year = currentDisplayMonth.getFullYear();
  const month = currentDisplayMonth.getMonth();

  monthYearDisplay.textContent = new Date(year, month).toLocaleDateString('en-US', { month: 'long', year: 'numeric' });

  // Clear existing days
  calendarDaysContainer.innerHTML = '';

  const firstDay = new Date(year, month, 1).getDay();
  const daysInMonth = new Date(year, month + 1, 0).getDate();
  const today = new Date();

  // Add empty cells for days before the first of the month
  for (let i = 0; i < firstDay; i++) {
    const emptyDiv = document.createElement('div');
    emptyDiv.className = 'calendar-day empty';
    calendarDaysContainer.appendChild(emptyDiv);
  }

  // Add day cells
  for (let day = 1; day <= daysInMonth; day++) {
    const dayDiv = document.createElement('div');
    dayDiv.className = 'calendar-day';

    // Create day number span
    const dayNumSpan = document.createElement('span');
    dayNumSpan.textContent = day;
    dayDiv.appendChild(dayNumSpan);

    const thisDate = new Date(year, month, day);
    const isToday = thisDate.toDateString() === today.toDateString();

    if (isToday) {
      dayDiv.classList.add('today');
    }

    // Check if there's a task on this day
    const task = getTaskForDate(thisDate);
    if (task) {
      dayDiv.classList.add('has-task');

      // Add color class based on task name
      const lowerTask = task.task.toLowerCase();
      if (lowerTask.includes('spray') || lowerTask.includes('monitor')) {
        dayDiv.classList.add('task-spray');
      } else if (lowerTask.includes('apply') || lowerTask.includes('fertilizer')) {
        dayDiv.classList.add('task-fertilizer');
      } else if (lowerTask.includes('irrigat') || lowerTask.includes('water')) {
        dayDiv.classList.add('task-irrigate');
      } else if (lowerTask.includes('harvest')) {
        dayDiv.classList.add('task-harvest');
      }

      // Add task info/tooltip (simple visual for now)
      dayDiv.title = `${task.stage}: ${task.task}`;

      // Add icon if defined
      const icon = getTaskIcon(task.task);
      const iconSpan = document.createElement('span');
      iconSpan.className = 'task-icon';
      iconSpan.textContent = icon;
      dayDiv.appendChild(iconSpan);
    }

    // Click event for day details
    dayDiv.addEventListener('click', () => {
      if (task) {
        alert(`📅 ${thisDate.toDateString()}\n🌱 Stage: ${task.stage}\n✅ Task: ${task.task}`);
      } else {
        // Optional: allow adding note?
      }
    });

    calendarDaysContainer.appendChild(dayDiv);
  }
}

function getTaskForDate(date) {
  const dateStr = date.toISOString().split('T')[0];
  return currentSchedule.find(t => t.date === dateStr);
}

function getTaskIcon(taskName) {
  for (const [key, icon] of Object.entries(TASK_ICONS)) {
    if (taskName.toLowerCase().includes(key.toLowerCase())) {
      return icon;
    }
  }
  return '📌';
}

function renderTodaysTasks() {
  const container = document.getElementById('todays-tasks');
  const today = new Date();
  const todayStr = today.toISOString().split('T')[0];

  // Find tasks for today or upcoming
  const upcomingTasks = currentSchedule.filter(t => t.date >= todayStr).slice(0, 3);

  if (upcomingTasks.length === 0) {
    container.innerHTML = '<div class="task-card"><div class="task-date">No upcoming tasks</div></div>';
    return;
  }

  container.innerHTML = upcomingTasks.map(task => {
    const taskDate = new Date(task.date);
    const isToday = task.date === todayStr;
    const dateLabel = isToday ? `${taskDate.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })} - Today` : taskDate.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });

    return `
      <div class="task-card">
        <div class="task-date">${dateLabel}</div>
        <div class="task-item">
          <span class="task-icon">${getTaskIcon(task.task)}</span>
          <span class="task-name">${task.task}</span>
          <input type="checkbox" class="task-checkbox">
        </div>
      </div>
    `;
  }).join('');
}

// Initialize with current month
renderCalendarGrid();


// ========================================
// Phase 5: Dashboard Logic
// ========================================
const viewToggle = document.getElementById('view-toggle');
const dashboardContainer = document.getElementById('dashboard-container');
const cesiumContainer = document.getElementById('cesiumContainer');

// Toggle between Globe and Dashboard
viewToggle.addEventListener('change', (e) => {
  if (e.target.checked) {
    // Show Dashboard, Hide Globe Interactions
    dashboardContainer.classList.remove('hidden');
    cesiumContainer.style.opacity = '0.3'; // Dim the globe
    cesiumContainer.style.pointerEvents = 'none'; // Disable globe interaction
  } else {
    // Show Globe
    dashboardContainer.classList.add('hidden');
    cesiumContainer.style.opacity = '1';
    cesiumContainer.style.pointerEvents = 'auto';
  }
});

// Update Weather Forecast (Mock data for now, can be connected to API)
function updateWeatherForecast() {
  // In a real app, fetch 7-day forecast from Open-Meteo
  // For now, we use static data in HTML, but we could dynamic update here
}

// Ensure Mandi ticker animation runs smoothly
const tickerContent = document.getElementById('mandi-ticker-content');
// Option: Duplicate content for seamless loop if needed
if (tickerContent) {
  tickerContent.innerHTML += tickerContent.innerHTML;
}
// Initialize the Cesium Viewer in the HTML element with the `cesiumContainer` ID.
const viewer = new Cesium.Viewer('cesiumContainer', {
  terrainProvider: await Cesium.createWorldTerrainAsync(),
  baseLayerPicker: false,
  geocoder: true, // Enable Search
  homeButton: true,
  sceneModePicker: true, // Useful for 2D/3D toggling
  navigationHelpButton: false,
  animation: false,
  timeline: false,
  fullscreenButton: false,
});

// Set the camera to a default view (India focus for Agritech)
viewer.camera.setView({
  destination: Cesium.Cartesian3.fromDegrees(78.9629, 20.5937, 10000000)
});

console.log("Cesium Viewer Initialized - Ready for Agritech features");

// Wrapper element for the risk report panel (created dynamically or in HTML)
const riskPanel = document.createElement('div');
riskPanel.id = 'risk-panel';
riskPanel.style.display = 'none';
document.body.appendChild(riskPanel);

// Handle Click Events
const handler = new Cesium.ScreenSpaceEventHandler(viewer.scene.canvas);
handler.setInputAction(async (movement) => {
  const cartesian = viewer.camera.pickEllipsoid(movement.position, viewer.scene.globe.ellipsoid);
  if (cartesian) {
    const cartographic = Cesium.Cartographic.fromCartesian(cartesian);
    const lon = Cesium.Math.toDegrees(cartographic.longitude);
    const lat = Cesium.Math.toDegrees(cartographic.latitude);

    console.log(`Clicked at: ${lat}, ${lon}`);
    showLoadingPanel(lat, lon);

    try {
      // Get selected crop from Calibration/Calendar Panel or default to Rice
      const selectedCrop = document.getElementById('crop-select')?.value || "Rice";

      // Call Local Backend (which now proxies to Open-Meteo)
      const response = await fetch(`http://localhost:8000/api/risk?lat=${lat}&lon=${lon}&crop=${selectedCrop}`);
      if (!response.ok) throw new Error("Backend API Failed");
      const data = await response.json();

      showRiskPanel(data, selectedCrop);
    } catch (e) {
      console.error("Error fetching risk data:", e);
      riskPanel.innerHTML = `<div class="p-4 text-red-500">Error fetching data. Ensure backend is running.</div>`;
    }
  }
}, Cesium.ScreenSpaceEventType.LEFT_CLICK);

function showLoadingPanel(lat, lon) {
  riskPanel.style.display = 'block';
  riskPanel.innerHTML = `
    <div class="risk-header">
      Analyzing Location...
      <span class="close-btn" onclick="document.getElementById('risk-panel').style.display='none'">×</span>
    </div>
    <div style="padding: 20px; text-align: center;">
      <p>Lat: ${lat.toFixed(4)}, Lon: ${lon.toFixed(4)}</p>
      <div class="loader">Loading Weather & Soil Data...</div>
    </div>
  `;
}

function showRiskPanel(data, cropName = "Rice") {
  const { environment, analysis } = data;
  const riskColor = analysis.risk_level === 'High' ? '#ef4444' : (analysis.risk_level === 'Medium' ? '#f59e0b' : '#10b981');

  riskPanel.innerHTML = `
    <div class="risk-header">
      🌱 Farm Risk Report (${cropName})
      <span class="close-btn" onclick="document.getElementById('risk-panel').style.display='none'">×</span>
    </div>
    <div class="risk-content">
      <div class="risk-score" style="border-color: ${riskColor}">
        <div style="color: ${riskColor}; font-weight: bold; font-size: 1.2rem;">${analysis.risk_level} RISK</div>
      </div>
      
      <div class="section-title">Analysis</div>
      <ul class="risk-list">
        ${analysis.alerts.map(alert => `<li>${alert}</li>`).join('')}
      </ul>

      <div class="stats-grid">
        <div class="stat-item">
          <span class="label">Temp</span>
          <span class="value">${environment.temp_c?.toFixed(1) || '--'}°C</span>
        </div>
        <div class="stat-item">
          <span class="label">Moisture</span>
          <span class="value">${environment.soil_moisture ? (environment.soil_moisture * 100).toFixed(0) + '%' : '--'}</span>
        </div>
        <div class="stat-item">
          <span class="label">Weather</span>
          <span class="value">${environment.weather_summary}</span>
        </div>
        <div class="stat-item">
          <span class="label">Wind</span>
          <span class="value">${environment.wind_speed} m/s</span>
        </div>
        <div class="stat-item">
          <span class="label">Rain</span>
          <span class="value">${environment.rain} mm</span>
        </div>
      </div>
    </div>
  `;
}


// ============================================
// n8n Chat Widget is now handled via the embedded script in index.html
// No custom chat code needed here anymore.
// ============================================

