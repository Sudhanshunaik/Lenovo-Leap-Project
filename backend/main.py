"""
FastAPI application for Air Quality API service.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Import Services
from services.weather_service import WeatherService
from services.soil_service import SoilService
from services.risk_engine import RiskEngine
from services.recommendation_engine import RecommendationEngine

weather_service = WeatherService()
soil_service = SoilService()
risk_engine = RiskEngine()
recommendation_engine = RecommendationEngine()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup: Initialize services
    print("✅ Service initialized")
    
    yield
    
    # Shutdown: Cleanup if needed
    print("🛑 Shutting down API service")


# Create FastAPI app
app = FastAPI(
    title="Agritech API",
    description="Backend service for Agritech Platform",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Agritech API",
        "version": "1.0.0"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check."""
    return {
        "status": "healthy"
    }


# ============================================
# Agritech Endpoints
# ============================================

@app.get("/api/weather", tags=["Agritech"])
async def get_weather(lat: float, lon: float):
    """Get current weather data for a location."""
    return await weather_service.get_current_weather(lat, lon)

@app.get("/api/soil", tags=["Agritech"])
async def get_soil(lat: float, lon: float):
    """Get soil data (real or simulated) for a location."""
    return await soil_service.get_soil_data(lat, lon)

@app.get("/api/risk", tags=["Agritech"])
async def calculate_risk(lat: float, lon: float, crop: str = "Rice"):
    """
    Calculate crop risk based on realtime weather and soil data.
    """
    # 1. Fetch Data Parallelly (in a real app, use asyncio.gather)
    weather = await weather_service.get_current_weather(lat, lon)
    soil = await soil_service.get_soil_data(lat, lon)
    
    # Check for errors
    if "error" in weather:
        return {"error": "Could not fetch weather data", "details": weather}
    
    # 2. Analyze Risk
    analysis = risk_engine.analyze_risk(weather, soil, crop_type=crop)
    
    return {
        "location": {"lat": lat, "lon": lon},
        "crop": crop,
        "environment": {
            "weather_summary": weather.get("weather", [{}])[0].get("description", "Unknown"),
            "temp_c": weather.get("main", {}).get("temp"),
            "soil_moisture": soil.get("moisture"),
            "wind_speed": weather.get("wind", {}).get("speed", 0),
            "rain": weather.get("rain", 0)
        },
        "analysis": analysis
    }


@app.get("/api/recommendations", tags=["Agritech"])
async def get_recommendations(lat: float, lon: float, crop: str = "Rice", stage: str = None):
    """
    Get AI-powered farming recommendations based on weather, soil, and crop.
    Returns pesticide, irrigation, and fertilizer advice.
    """
    # 1. Fetch data
    weather = await weather_service.get_current_weather(lat, lon)
    soil = await soil_service.get_soil_data(lat, lon)
    
    if "error" in weather:
        return {"error": "Could not fetch weather data", "details": weather}
    
    # 2. Get risk analysis first
    analysis = risk_engine.analyze_risk(weather, soil, crop_type=crop)
    
    # 3. Get recommendations based on analysis
    soil_moisture = soil.get("moisture", 0.2)
    forecast_rain = weather.get("rain", 0)
    
    recommendations = recommendation_engine.get_all_recommendations(
        crop=crop,
        alerts=analysis.get("alerts", []),
        soil_moisture=soil_moisture,
        forecast_rain=forecast_rain,
        growth_stage=stage
    )
    
    return {
        "location": {"lat": lat, "lon": lon},
        "crop": crop,
        "growth_stage": stage,
        "risk_level": analysis.get("risk_level", "Low"),
        "recommendations": recommendations
    }


# Chat Request Model
from pydantic import BaseModel
class ChatRequest(BaseModel):
    message: str

@app.post("/api/chat", tags=["AI Chat"])
async def chat_endpoint(request: ChatRequest):
    """
    Proxy chat requests to Gemini via OpenRouter.
    """
    import httpx
    
    api_key = os.getenv("GEMINI_API_KEY")
    api_url = os.getenv("GEMINI_API_URL", "https://openrouter.ai/api/v1/chat/completions")
    
    if not api_key:
        return {"error": "API Key not configured"}

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:5173", # Optional for OpenRouter
        "X-Title": "Agritech Platform"
    }
    
    payload = {
        "model": "google/gemini-2.0-flash-lite-preview-02-05:free",
        "messages": [
            {"role": "system", "content": "You are a helpful agricultural assistant for the Konkan region of India. Answer questions about crops, soil, and farming practices concisely."},
            {"role": "user", "content": request.message}
        ]
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(api_url, json=payload, headers=headers, timeout=30.0)
            response.raise_for_status()
            data = response.json()
            # Extract just the text response
            ai_message = data['choices'][0]['message']['content']
            return {"response": ai_message}
        except Exception as e:
            print(f"Chat API Error: {e}")
            return {"error": "Failed to get response from AI"}


# ============================================
# n8n Webhook Proxy (Bypasses CORS)
# ============================================
class N8nChatRequest(BaseModel):
    message: str
    sessionId: str = "default"

N8N_WEBHOOK_URL = "https://mrboog.app.n8n.cloud/webhook/71754d42-da80-472f-8169-70d9f5b6b406"

@app.post("/api/n8n-chat", tags=["AI Chat"])
async def n8n_chat_proxy(request: N8nChatRequest):
    """
    Proxy chat requests to n8n webhook (bypasses CORS).
    """
    import httpx
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                N8N_WEBHOOK_URL,
                json={"message": request.message, "sessionId": request.sessionId},
                timeout=30.0
            )
            response.raise_for_status()
            data = response.json()
            return data
        except httpx.HTTPStatusError as e:
            print(f"n8n HTTP Error: {e}")
            return {"error": f"n8n returned status {e.response.status_code}"}
        except Exception as e:
            print(f"n8n Proxy Error: {e}")
            return {"error": "Failed to reach n8n workflow"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
