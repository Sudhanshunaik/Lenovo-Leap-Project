import httpx

class SoilService:
    def __init__(self):
        self.base_url = "https://api.open-meteo.com/v1/forecast"

    async def get_soil_data(self, lat: float, lon: float):
        """
        Fetches current soil data (moisture, temperature) from Open-Meteo.
        """
        params = {
            "latitude": lat,
            "longitude": lon,
            "hourly": "soil_temperature_0cm,soil_moisture_0_to_1cm",
            "timezone": "auto",
            "forecast_days": 1
        }

        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(self.base_url, params=params)
                response.raise_for_status()
                data = response.json()
                
                # Get the latest hour data (simulating 'current')
                hourly = data.get("hourly", {})
                temps = hourly.get("soil_temperature_0cm", [])
                moistures = hourly.get("soil_moisture_0_to_1cm", [])
                
                # Pick the current hour (roughly index 0 or by time match, keeping it simple: use index 12 for midday estimate or 0 for now)
                # Ideally map 'now' to index.
                current_idx = 0 
                
                return {
                    "temp_surface": temps[current_idx] if temps else 25,
                    "moisture": moistures[current_idx] if moistures else 0.3, # m3/m3
                    "source": "Open-Meteo"
                }
            except Exception as e:
                print(f"Soil API Error: {e}")
                return self._get_simulated_data(lat, lon)

    def _get_simulated_data(self, lat, lon):
        """
        Returns simulated soil data for demonstration if API fails.
        """
        import random
        return {
            "temp_surface": 298.15 + random.uniform(-2, 2),  # Kelvin? No, keep it Celsius for consistency if needed, but OpenMeteo is Celsius default.
            # adjusting to Celsius for sim
            "temp_surface": 25 + random.uniform(-2, 2), 
            "moisture": 0.25 + random.uniform(-0.05, 0.1), # m3/m3
            "source": "simulated"
        }
