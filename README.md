# Lenovo Project - Air Quality Globe

This project visualizes hyperlocal 3D air quality data on a globe.

## Structure
- **backend**: FastAPI service (Python) running on port 8000.
- **frontend**: Vite + React/Vanilla JS application running on port 5173.

## Getting Started

### Prerequisites
- Python 3.8+
- Node.js & npm

### Setup
1. **Backend**:
   ```bash
   cd backend
   pip install -r requirements.txt
   # Ensure .env has valid OPENWEATHERMAP_API_KEY
   ```

2. **Frontend**:
   ```bash
   cd frontend
   npm install
   ```

## Running the Project

### Option 1: VS Code (Recommended)
1. Open the project in VS Code.
2. Go to the **Run and Debug** tab (Ctrl+Shift+D).
3. Select **Full Stack Run** from the dropdown.
4. Press **F5**.
   - This will start the Python backend.
   - This will start the Vite frontend and open Chrome.

### Option 2: Terminal
**Terminal 1 (Backend):**
```bash
cd backend
python main.py
```

**Terminal 2 (Frontend):**
```bash
cd frontend
npm run dev
```
Open [http://localhost:5173](http://localhost:5173) in your browser.
