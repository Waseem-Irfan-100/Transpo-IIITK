EF = {
    "petrol": 2.31,  # kg CO₂/L
    "diesel": 2.68
}

VEHICLE_CONFIG = {
    "auto": {"fuel": "petrol", "mileage_kmpl": 30},
    "sedan": {"fuel": "petrol", "mileage_kmpl": 15},
    "muv_5": {"fuel": "petrol", "mileage_kmpl": 13},
    "muv_6": {"fuel": "petrol", "mileage_kmpl": 12},
    "innova_7": {"fuel": "diesel", "mileage_kmpl": 10},
    "city_bus": {"fuel": "diesel", "mileage_kmpl": 4}
}

def calculate_shared_saving(
    baseline_distance_km: float,
    baseline_mileage_kmpl: float,
    baseline_fuel_type: str,
    route_distance_km: float,
    vehicle_mileage_kmpl: float,
    vehicle_fuel_type: str,
    occupancy: int
):
    # What this person would have consumed alone
    baseline_fuel = (
        baseline_distance_km / baseline_mileage_kmpl
    )
    
    # Total fuel consumed by shared vehicle
    vehicle_fuel = (
        route_distance_km / vehicle_mileage_kmpl
    )
    
    # Person's attributed share
    actual_fuel = vehicle_fuel / occupancy
    
    baseline_co2 = baseline_fuel * EF[baseline_fuel_type]
    actual_co2 = actual_fuel * EF[vehicle_fuel_type]
    
    saved_co2 = max(0, baseline_co2 - actual_co2)
    
    # 1 point = 10 g CO₂
    points = round(saved_co2 * 100)
    
    return {
        "baseline_fuel_l": baseline_fuel,
        "vehicle_fuel_l": vehicle_fuel,
        "actual_fuel_l": actual_fuel,
        "baseline_co2_g": baseline_co2 * 1000,
        "actual_co2_g": actual_co2 * 1000,
        "co2_saved_kg": saved_co2,
        "co2_saved_g": saved_co2 * 1000,
        "points": points
    }

def calculate_bus_saving(
    distance_km: float,
    solo_mileage_kmpl: float,
    solo_fuel_type: str,
    bus_mileage_kmpl: float,
    bus_occupancy: int
):
    solo_fuel = distance_km / solo_mileage_kmpl
    bus_fuel_per_person = (
        distance_km / bus_mileage_kmpl
    ) / bus_occupancy
    
    solo_co2 = solo_fuel * EF[solo_fuel_type]
    bus_co2 = bus_fuel_per_person * EF["diesel"]
    
    saved_co2 = max(0, solo_co2 - bus_co2)
    
    return {
        "baseline_co2_g": solo_co2 * 1000,
        "actual_co2_g": bus_co2 * 1000,
        "co2_saved_kg": saved_co2,
        "co2_saved_g": saved_co2 * 1000,
        "points": round(saved_co2 * 100)
    }
