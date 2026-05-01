# Agritech Platform - Farmer Risk Assessment & AI Assistant

![Agritech Dashboard Banner](https://via.placeholder.com/1200x400?text=Agritech+Platform+-+Lenovo+Leap+Project)

A full-stack agricultural technology platform built for the **Lenovo Leap Hackathon**. This project empowers farmers with real-time risk assessment, hyperlocal 3D data visualization, and an AI-powered farming assistant tailored for the Konkan region and beyond.

## 🌟 Key Features

- **Interactive 3D Globe & Dashboard View**: Toggle between a global CesiumJS 3D visualization and a localized farmer dashboard.
- **Real-time Market & Weather Data**: Live Mandi market prices ticker and a 7-day weather forecast to help farmers make informed decisions.
- **Soil Health Monitoring**: Visual gauges representing critical soil nutrients (Nitrogen, Phosphorus, Potassium).
- **Crop Cycle Management**: A detailed calendar interface to track crop growth stages (sowing, vegetative, flowering, harvesting) with customized daily tasks.
- **AI-Powered Recommendations**: Context-aware, automated advice on irrigation, pesticides, and fertilizers based on current weather, soil moisture, and crop type.
- **Smart Chat Assistant**: An integrated chat widget powered by Google Gemini and n8n workflows that acts as a 24/7 farming companion.

## 🏗️ Architecture & Tech Stack

### Frontend
- **Framework**: Vite + Vanilla JS / HTML
- **Styling**: Tailwind CSS & Vanilla CSS
- **3D Visualization**: CesiumJS (`vite-plugin-cesium`)
- **Integration**: n8n chat widget integration

### Backend
- **Framework**: FastAPI (Python 3.8+)
- **Engines**: 
  - Risk Engine for analyzing weather & soil data.
  - Recommendation Engine for actionable AI advice.
- **AI / Automation**: Proxies to Google Gemini (via OpenRouter) and custom n8n webhook workflows.

## 🚀 Getting Started

### Prerequisites
- [Node.js](https://nodejs.org/) (v16+)
- [Python](https://www.python.org/) (3.8+)
- OpenWeatherMap API Key (for realtime weather)
- Gemini API Key / OpenRouter API Key (for AI chat)

### 1. Backend Setup
Navigate to the backend directory, install the required Python packages, and run the FastAPI server:
```bash
cd backend

# (Optional) Create a virtual environment
python -m venv venv
# Windows: venv\Scripts\activate
# Mac/Linux: source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure your environment variables
# Ensure your .env file has valid API keys (e.g., OPENWEATHERMAP_API_KEY, GEMINI_API_KEY)
cp .env.example .env

# Run the server
python main.py
# Or using uvicorn: uvicorn main:app --reload --host 0.0.0.0 --port 8000
```
The backend will run at `http://localhost:8000`.

### 2. Frontend Setup
Navigate to the frontend directory, install the Node dependencies, and start the development server:
```bash
cd frontend

# Install dependencies
npm install

# Start the dev server
npm run dev
```
The frontend will be available at `http://localhost:5173`.

## 💻 Running the Project (VS Code)

If you are using Visual Studio Code, you can run both the frontend and backend simultaneously:
1. Open the project root in VS Code.
2. Go to the **Run and Debug** tab (`Ctrl+Shift+D`).
3. Select **Full Stack Run** from the dropdown menu.
4. Press **F5**. This will start the Python backend and Vite frontend concurrently.

## 🔗 API Endpoints (Backend)

- `GET /api/weather` - Fetch current weather data for a location.
- `GET /api/soil` - Fetch soil data for a location.
- `GET /api/risk` - Calculate crop risk based on real-time environmental data.
- `GET /api/recommendations` - Get AI-powered farming recommendations (pesticide, irrigation, fertilizer).
- `POST /api/chat` - Chat proxy to Gemini AI.
- `POST /api/n8n-chat` - Chat proxy to custom n8n workflow.

## 🤝 Contributing
Feel free to open an issue or submit a pull request if you'd like to contribute to this project!

## 📄 License
This project is open-source and available under the MIT License.
