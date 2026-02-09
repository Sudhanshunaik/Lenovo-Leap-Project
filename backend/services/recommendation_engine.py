"""
AI Recommendation Engine for Farming
Provides prescriptive actions for pesticides, irrigation, and fertilizers.
"""

class RecommendationEngine:
    """
    Generates AI-powered recommendations based on crop, growth stage, weather, and soil data.
    """
    
    # Pesticide recommendations by crop and disease/pest
    PESTICIDE_DB = {
        "Rice": {
            "Blast Disease": {
                "name": "Tricyclazole 75% WP",
                "dosage": "0.6g per liter of water",
                "timing": "Apply early morning or evening",
                "organic_alt": "Neem oil spray (5ml/L)"
            },
            "Brown Plant Hopper": {
                "name": "Imidacloprid 17.8% SL",
                "dosage": "0.5ml per liter",
                "timing": "Apply when pest count exceeds 5/hill",
                "organic_alt": "Beauveria bassiana spray"
            }
        },
        "Wheat": {
            "Yellow Rust": {
                "name": "Propiconazole 25% EC",
                "dosage": "1ml per liter",
                "timing": "Apply at first sign of pustules",
                "organic_alt": "Sulfur dust application"
            },
            "Aphids": {
                "name": "Thiamethoxam 25% WG",
                "dosage": "0.2g per liter",
                "timing": "Apply during cool morning hours",
                "organic_alt": "Soap spray (10g/L)"
            }
        },
        "Cotton": {
            "Pink Bollworm": {
                "name": "Emamectin Benzoate 5% SG",
                "dosage": "0.4g per liter",
                "timing": "Apply at boll formation stage",
                "organic_alt": "Pheromone traps + Bt spray"
            },
            "Whitefly": {
                "name": "Spiromesifen 22.9% SC",
                "dosage": "0.8ml per liter",
                "timing": "Apply in evening hours",
                "organic_alt": "Yellow sticky traps + Neem"
            }
        },
        "Corn": {
            "Fall Armyworm": {
                "name": "Spinetoram 11.7% SC",
                "dosage": "0.5ml per liter",
                "timing": "Apply to whorl during early infestation",
                "organic_alt": "Bt (Bacillus thuringiensis) spray"
            },
            "Stalk Rot": {
                "name": "Carbendazim 50% WP",
                "dosage": "1g per liter (soil drench)",
                "timing": "Apply preventively before monsoon",
                "organic_alt": "Trichoderma viride application"
            }
        },
        "Mango": {
            "Powdery Mildew": {
                "name": "Hexaconazole 5% EC",
                "dosage": "1ml per liter",
                "timing": "Spray at panicle emergence",
                "organic_alt": "Sulfur 80% WP (2g/L)"
            },
            "Mango Hopper": {
                "name": "Lambda-cyhalothrin 5% EC",
                "dosage": "0.5ml per liter",
                "timing": "Spray during flowering",
                "organic_alt": "Neem oil (3%) spray"
            }
        },
        "Sugarcane": {
            "Early Shoot Borer": {
                "name": "Chlorantraniliprole 18.5% SC",
                "dosage": "0.4ml per liter",
                "timing": "Apply at 30-45 days after planting",
                "organic_alt": "Trichogramma egg parasitoid release"
            },
            "Red Rot": {
                "name": "Carbendazim 50% WP",
                "dosage": "1g per liter (sett treatment)",
                "timing": "Treat setts before planting",
                "organic_alt": "Hot water treatment (50°C, 2hrs)"
            }
        },
        "Soybean": {
            "Stem Fly": {
                "name": "Thiamethoxam 30% FS",
                "dosage": "10ml per kg seed",
                "timing": "Seed treatment before sowing",
                "organic_alt": "Intercrop with sorghum"
            },
            "Leaf Defoliators": {
                "name": "Quinalphos 25% EC",
                "dosage": "2ml per liter",
                "timing": "Apply when defoliation exceeds 25%",
                "organic_alt": "NPV (Nuclear Polyhedrosis Virus)"
            }
        },
        "Groundnut": {
            "Tikka Disease": {
                "name": "Mancozeb 75% WP",
                "dosage": "2.5g per liter",
                "timing": "Spray when spots appear",
                "organic_alt": "Pseudomonas fluorescens spray"
            },
            "Leaf Miner": {
                "name": "Profenophos 50% EC",
                "dosage": "2ml per liter",
                "timing": "Apply at early infestation",
                "organic_alt": "Neem seed kernel extract"
            }
        }
    }

    # Irrigation guidelines by crop
    IRRIGATION_GUIDELINES = {
        "Rice": {"optimal_moisture": 0.35, "critical_stages": ["Transplanting", "Flowering"], "method": "Flood irrigation"},
        "Wheat": {"optimal_moisture": 0.25, "critical_stages": ["CRI Stage", "Flowering"], "method": "Border/Sprinkler"},
        "Cotton": {"optimal_moisture": 0.22, "critical_stages": ["Flowering", "Boll formation"], "method": "Drip/Furrow"},
        "Corn": {"optimal_moisture": 0.28, "critical_stages": ["Tasseling", "Grain filling"], "method": "Furrow/Sprinkler"},
        "Mango": {"optimal_moisture": 0.20, "critical_stages": ["Flowering", "Fruit set"], "method": "Basin/Drip"},
        "Sugarcane": {"optimal_moisture": 0.30, "critical_stages": ["Tillering", "Grand growth"], "method": "Furrow"},
        "Soybean": {"optimal_moisture": 0.25, "critical_stages": ["Flowering", "Pod filling"], "method": "Sprinkler"},
        "Groundnut": {"optimal_moisture": 0.22, "critical_stages": ["Pegging", "Pod development"], "method": "Sprinkler/Drip"}
    }

    # Fertilizer recommendations by crop and stage
    FERTILIZER_DB = {
        "Rice": {
            "Sowing": {"npk": "20-20-0", "qty": "50 kg/acre", "method": "Basal application"},
            "Vegetative": {"npk": "46-0-0 (Urea)", "qty": "25 kg/acre", "method": "Top dressing"},
            "Reproductive": {"npk": "0-0-60 (MOP)", "qty": "15 kg/acre", "method": "Top dressing"}
        },
        "Wheat": {
            "Sowing": {"npk": "12-32-16", "qty": "50 kg/acre", "method": "Basal"},
            "Tillering": {"npk": "46-0-0 (Urea)", "qty": "30 kg/acre", "method": "Top dressing"}
        },
        "Cotton": {
            "Sowing": {"npk": "20-20-0", "qty": "40 kg/acre", "method": "Basal"},
            "Squaring": {"npk": "46-0-0", "qty": "20 kg/acre", "method": "Side dressing"},
            "Flowering": {"npk": "0-0-60", "qty": "10 kg/acre", "method": "Foliar spray"}
        },
        "Corn": {
            "Sowing": {"npk": "20-20-0", "qty": "50 kg/acre", "method": "Basal"},
            "Knee-high": {"npk": "46-0-0", "qty": "40 kg/acre", "method": "Side dressing"}
        },
        "Mango": {
            "Pre-flowering": {"npk": "10-26-26", "qty": "500g/tree", "method": "Ring application"},
            "Fruit development": {"npk": "0-0-50", "qty": "250g/tree", "method": "Foliar spray"}
        },
        "Sugarcane": {
            "Planting": {"npk": "20-20-0", "qty": "100 kg/acre", "method": "Furrow"},
            "Grand growth": {"npk": "46-0-0", "qty": "50 kg/acre", "method": "Side dressing"}
        },
        "Soybean": {
            "Sowing": {"npk": "20-80-20", "qty": "60 kg/acre", "method": "Basal"}
        },
        "Groundnut": {
            "Sowing": {"npk": "10-20-20", "qty": "50 kg/acre", "method": "Basal"},
            "Pegging": {"npk": "Gypsum", "qty": "200 kg/acre", "method": "Top dressing"}
        }
    }

    def get_pesticide_recommendation(self, crop: str, alerts: list) -> list:
        """
        Returns pesticide recommendations based on detected risks.
        """
        recommendations = []
        crop_pesticides = self.PESTICIDE_DB.get(crop, {})

        for alert in alerts:
            for disease, remedy in crop_pesticides.items():
                if disease.lower() in alert.lower():
                    recommendations.append({
                        "type": "pesticide",
                        "trigger": alert,
                        "product": remedy["name"],
                        "dosage": remedy["dosage"],
                        "timing": remedy["timing"],
                        "organic_alternative": remedy["organic_alt"]
                    })
                    break

        return recommendations

    def get_irrigation_recommendation(self, crop: str, soil_moisture: float, forecast_rain: float = 0) -> dict:
        """
        Returns irrigation advice based on soil moisture and forecast.
        """
        guidelines = self.IRRIGATION_GUIDELINES.get(crop, {"optimal_moisture": 0.25, "method": "Sprinkler"})
        optimal = guidelines["optimal_moisture"]

        if soil_moisture < optimal * 0.6:
            urgency = "Critical"
            action = f"Irrigate immediately using {guidelines['method']}. Soil is severely dry."
        elif soil_moisture < optimal * 0.85:
            if forecast_rain > 5:
                urgency = "Low"
                action = f"Rain expected ({forecast_rain}mm). Monitor and irrigate if rain doesn't occur."
            else:
                urgency = "Moderate"
                action = f"Schedule irrigation within 24-48 hours using {guidelines['method']}."
        else:
            urgency = "None"
            action = "Soil moisture is adequate. No irrigation needed."

        return {
            "type": "irrigation",
            "urgency": urgency,
            "current_moisture": f"{soil_moisture * 100:.0f}%",
            "optimal_moisture": f"{optimal * 100:.0f}%",
            "recommendation": action,
            "method": guidelines["method"]
        }

    def get_fertilizer_recommendation(self, crop: str, growth_stage: str = None) -> dict:
        """
        Returns fertilizer recommendation based on crop and stage.
        """
        crop_fert = self.FERTILIZER_DB.get(crop, {})
        
        # Try to match stage
        if growth_stage:
            for stage, fert in crop_fert.items():
                if stage.lower() in growth_stage.lower() or growth_stage.lower() in stage.lower():
                    return {
                        "type": "fertilizer",
                        "stage": stage,
                        "npk_formula": fert["npk"],
                        "quantity": fert["qty"],
                        "method": fert["method"]
                    }

        # Default to first available
        if crop_fert:
            first_stage = list(crop_fert.keys())[0]
            fert = crop_fert[first_stage]
            return {
                "type": "fertilizer",
                "stage": first_stage,
                "npk_formula": fert["npk"],
                "quantity": fert["qty"],
                "method": fert["method"]
            }

        return {"type": "fertilizer", "recommendation": "No specific recommendation available."}

    def get_all_recommendations(self, crop: str, alerts: list, soil_moisture: float, forecast_rain: float = 0, growth_stage: str = None) -> dict:
        """
        Aggregates all recommendations into a single response.
        """
        return {
            "pesticides": self.get_pesticide_recommendation(crop, alerts),
            "irrigation": self.get_irrigation_recommendation(crop, soil_moisture, forecast_rain),
            "fertilizer": self.get_fertilizer_recommendation(crop, growth_stage)
        }
