
class RiskEngine:
    def __init__(self):
        pass

    def analyze_risk(self, weather_data, soil_data, crop_type="Rice"):
        """
        Analyzes risks based on weather and soil entries.
        Returns a risk level and a list of specific alerts.
        """
        risks = []
        overall_risk = "Low"
        
        # Extract Data
        # Weather
        main_weather = weather_data.get("main", {})
        temp_c = main_weather.get("temp", 25)
        humidity = main_weather.get("humidity", 50)
        wind_speed = weather_data.get("wind", {}).get("speed", 0)
        rain = weather_data.get("rain", 0)
        
        # Soil (Standardized to Celsius and m3/m3)
        # Adapt for different source formats
        if "t0" in soil_data: # Legacy Kelvin format
             soil_temp_c = soil_data.get("t0") - 273.15
        else: # New Celsius format
             soil_temp_c = soil_data.get("temp_surface", 25)

        soil_moisture = soil_data.get("moisture", 0.2) # Volumetric water content m3/m3


        # logic for Rice (Paddy)
        if crop_type == "Rice":
            # 1. Blast Disease Risk: High Humidity + Moderate Temp
            if humidity > 85 and 20 <= temp_c <= 30:
                risks.append("High risk of Blast Disease (Fungal).")
                overall_risk = "High"
            
            # 2. Water Stress
            if soil_moisture < 0.15:
                risks.append("Water Stress Detected: Soil moisture critically low.")
                if overall_risk != "High": overall_risk = "Medium"
                
            # 3. Wind Damage
            if wind_speed > 10: # m/s
                risks.append("High Wind Alert: Potential crop lodging.")
                overall_risk = "High"

        # logic for Wheat
        elif crop_type == "Wheat":
            # 1. Yellow Rust: Cool temp (10-20C) + High Humidity/Rain
            if 10 <= temp_c <= 20 and (humidity > 80 or rain > 0):
                risks.append("Yellow Rust Alert: Favorable weather detected.")
                overall_risk = "High"
            
            # 2. Heat Stress
            if temp_c > 30:
                risks.append("Heat Stress: Terminal heat may reduce yield.")
                if overall_risk != "High": overall_risk = "Medium"

        # logic for Cotton
        elif crop_type == "Cotton":
            # 1. Bollworm: Warm (25-35C) + High Humidity
            if 25 <= temp_c <= 35 and humidity > 60:
                risks.append("Pink Bollworm Alert: High infestation risk.")
                overall_risk = "High"
            
            # 2. Excessive Rain
            if rain > 5:
                risks.append("Excessive Rain: Risk of Boll Rot.")
                overall_risk = "High"

        # logic for Corn (Maize)
        elif crop_type == "Corn":
            # 1. Stalk Rot: Waterlogging
            if soil_moisture > 0.35 or rain > 10:
                risks.append("Stalk Rot Alert: Avoid waterlogging.")
                overall_risk = "High"
            
            # 2. Dry Spell
            if humidity < 40:
                risks.append("Dry Spell Monitor: Armyworm risk if rain follows.")
                if overall_risk != "High": overall_risk = "Medium"

        # logic for Mango (common in Konkan)
        elif crop_type == "Mango":
            # 1. Powdery Mildew: Cool nights + Humid days
            if 15 <= temp_c <= 25 and humidity > 80:
                risks.append("Risk of Powdery Mildew.")
                if overall_risk != "High": overall_risk = "Medium"
            
            # 2. Heat Stress
            if temp_c > 35:
                risks.append("Heat Stress: Fruit drop risk.")
                overall_risk = "High"

        if not risks:
            risks.append("Conditions favorable.")

        return {
            "risk_level": overall_risk,
            "alerts": risks,
            "summary": f"Analyzed for {crop_type}: {overall_risk} Risk."
        }
