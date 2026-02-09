/**
 * Smart AI Calendar Service
 * Generates a crop schedule based on Sowing Date.
 */

const CROP_TIMELINES = {
    Rice: [
        { day: 0, stage: 'Sowing', task: 'Sow seeds in nursery' },
        { day: 10, stage: 'Seedling', task: 'Apply weak fertilizer' },
        { day: 25, stage: 'Transplanting', task: 'Move directly to main field' },
        { day: 45, stage: 'Vegetative', task: 'Monitor for Blast Disease' },
        { day: 55, stage: 'Vegetative', task: 'Spray Tricyclazole if humid' },
        { day: 70, stage: 'Reproductive', task: 'Apply Urea (Top Dressing)' },
        { day: 100, stage: 'Ripening', task: 'Drain water from field' },
        { day: 120, stage: 'Harvest', task: 'Harvest crop' }
    ],
    Wheat: [
        { day: 0, stage: 'Sowing', task: 'Sow seeds' },
        { day: 21, stage: 'CRI Stage', task: 'First Irrigation (Critical)' },
        { day: 45, stage: 'Tillering', task: 'Apply Nitrogen' },
        { day: 60, stage: 'Tillering', task: 'Spray for Aphid control' },
        { day: 80, stage: 'Flowering', task: 'Monitor for Rust' },
        { day: 85, stage: 'Flowering', task: 'Spray Propiconazole if rust detected' },
        { day: 110, stage: 'Dough Stage', task: 'Stop Irrigation' },
        { day: 130, stage: 'Harvest', task: 'Harvest crop' }
    ],
    Cotton: [
        { day: 0, stage: 'Sowing', task: 'Sow seeds' },
        { day: 20, stage: 'Seedling', task: 'Apply basal fertilizer' },
        { day: 45, stage: 'Squaring', task: 'First spray for sucking pests' },
        { day: 60, stage: 'Squaring', task: 'Apply nitrogen side dressing' },
        { day: 80, stage: 'Flowering', task: 'Monitor for Bollworm' },
        { day: 90, stage: 'Flowering', task: 'Spray Emamectin if bollworm detected' },
        { day: 120, stage: 'Boll formation', task: 'Apply potash (foliar)' },
        { day: 150, stage: 'Boll opening', task: 'First picking' },
        { day: 180, stage: 'Harvest', task: 'Final harvest' }
    ],
    Corn: [
        { day: 0, stage: 'Sowing', task: 'Sow seeds' },
        { day: 15, stage: 'Seedling', task: 'Apply basal fertilizer' },
        { day: 25, stage: 'Vegetative', task: 'Monitor for Fall Armyworm' },
        { day: 30, stage: 'Vegetative', task: 'Spray Spinetoram if armyworm seen' },
        { day: 45, stage: 'Knee-high', task: 'Side dress with Urea' },
        { day: 60, stage: 'Tasseling', task: 'Critical irrigation' },
        { day: 75, stage: 'Grain filling', task: 'Monitor for stalk rot' },
        { day: 100, stage: 'Harvest', task: 'Harvest crop' }
    ],
    Mango: [
        { day: 0, stage: 'Pre-flowering', task: 'Apply 10-26-26 fertilizer' },
        { day: 15, stage: 'Flowering', task: 'Spray for Mango Hopper' },
        { day: 30, stage: 'Flowering', task: 'Monitor for Powdery Mildew' },
        { day: 45, stage: 'Fruit set', task: 'Spray Hexaconazole if mildew' },
        { day: 60, stage: 'Fruit development', task: 'Apply potash foliar spray' },
        { day: 90, stage: 'Fruit development', task: 'Irrigate if dry spell' },
        { day: 120, stage: 'Ripening', task: 'Reduce irrigation' },
        { day: 150, stage: 'Harvest', task: 'Harvest mangoes' }
    ],
    Sugarcane: [
        { day: 0, stage: 'Planting', task: 'Plant setts (treat with Carbendazim)' },
        { day: 30, stage: 'Germination', task: 'Gap filling' },
        { day: 45, stage: 'Tillering', task: 'Apply nitrogen' },
        { day: 60, stage: 'Tillering', task: 'Monitor for Early Shoot Borer' },
        { day: 90, stage: 'Grand growth', task: 'Apply Urea side dressing' },
        { day: 120, stage: 'Grand growth', task: 'Earthing up' },
        { day: 180, stage: 'Maturity', task: 'Spray for Pyrilla if seen' },
        { day: 300, stage: 'Harvest', task: 'Harvest cane' }
    ],
    Soybean: [
        { day: 0, stage: 'Sowing', task: 'Sow treated seeds (Thiamethoxam)' },
        { day: 15, stage: 'Seedling', task: 'Monitor for Stem Fly' },
        { day: 25, stage: 'Vegetative', task: 'Apply basal fertilizer' },
        { day: 45, stage: 'Flowering', task: 'Critical irrigation' },
        { day: 55, stage: 'Flowering', task: 'Monitor for defoliators' },
        { day: 60, stage: 'Flowering', task: 'Spray Quinalphos if needed' },
        { day: 75, stage: 'Pod filling', task: 'Second irrigation' },
        { day: 100, stage: 'Harvest', task: 'Harvest soybeans' }
    ],
    Groundnut: [
        { day: 0, stage: 'Sowing', task: 'Sow seeds' },
        { day: 20, stage: 'Seedling', task: 'Apply basal fertilizer' },
        { day: 35, stage: 'Flowering', task: 'Monitor for Tikka Disease' },
        { day: 45, stage: 'Pegging', task: 'Apply Gypsum (200 kg/acre)' },
        { day: 50, stage: 'Pegging', task: 'Spray Mancozeb if spots appear' },
        { day: 60, stage: 'Pod development', task: 'Critical irrigation' },
        { day: 75, stage: 'Pod development', task: 'Monitor for Leaf Miner' },
        { day: 110, stage: 'Harvest', task: 'Harvest groundnuts' }
    ]
};

export function generateSchedule(cropType, sowingDateStr) {
    const sowingDate = new Date(sowingDateStr);
    const timeline = CROP_TIMELINES[cropType] || [];

    return timeline.map(event => {
        const eventDate = new Date(sowingDate);
        eventDate.setDate(sowingDate.getDate() + event.day);

        return {
            date: eventDate.toISOString().split('T')[0],
            ...event,
            status: 'pending' // pending, completed, postponed
        };
    });
}

export function checkWeatherConflict(scheduleItem, weatherForecast) {
    // Mock logic: If rain is > 50% on a fertilizer/pesticide day, suggest postponement.
    if (scheduleItem.task.includes('Apply') || scheduleItem.task.includes('Spray')) {
        if (weatherForecast.rain_prob > 50) {
            return {
                conflict: true,
                reason: "Heavy Rain Prediction",
                suggestion: "Postpone by 2 days"
            };
        }
    }
    return null;
}
