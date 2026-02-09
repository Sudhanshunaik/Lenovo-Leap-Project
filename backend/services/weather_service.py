import httpx

class WeatherService:
    def __init__(self):
        self.base_url = "https://api.open-meteo.com/v1/forecast"

    async def get_current_weather(self, lat: float, lon: float):
        """
        Fetches current weather data from Open-Meteo (Free, No Key).
        """
        params = {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,precipitation,rain,weather_code,windspeed_10m",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
            "timezone": "auto"
        }

        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(self.base_url, params=params)
                response.raise_for_status()
                data = response.json()
                
                # Format to match our internal schema
                current = data.get("current", {})
                return {
                    "main": {
                        "temp": current.get("temperature_2m"),
                        "humidity": current.get("relative_humidity_2m")
                    },
                    "weather": [{
                        "description": self._get_weather_desc(current.get("weather_code")),
                        "code": current.get("weather_code")
                    }],
                    "wind": {
                        "speed": current.get("windspeed_10m", 0)
                    },
                    "rain": current.get("rain", 0)
                }
            except Exception as e:
                print(f"Weather API Error: {e}")
                return {"error": "Failed to fetch weather data"}

    def _get_weather_desc(self, code):
        """Map WMO codes to text"""
        if code is None: return "Unknown"
        if code == 0: return "Clear sky"
        if code in [1, 2, 3]: return "Partly cloudy"
        if code in [45, 48]: return "Fog"
        if code in [51, 53, 55]: return "Drizzle"
        if code in [61, 63, 65]: return "Rain"
        if code in [71, 73, 75]: return "Snow"
        if code in [95, 96, 99]: return "Thunderstorm"
        return "Cloudy"
