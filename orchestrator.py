import asyncio
import time
import random
import json
import math
import networkx as nx
from typing import Dict, List, Any, Callable

# Standard definitions of available agents
AGENT_METADATA = {
    # Scenario 1: Fitness
    "body_analysis": {
        "name": "Body Analysis Agent",
        "description": "Analyzes biomechanical parameters and physique goals.",
        "inputs": ["age", "gender", "height", "weight", "goal", "target_weight"],
        "outputs": ["bmi", "daily_calories", "target_physique"],
        "cost_per_run": 0.01
    },
    "workout_plan": {
        "name": "Workout Planner Agent",
        "description": "Generates customized muscle building or fat loss schedules.",
        "inputs": ["target_physique", "workout_days", "equipment"],
        "outputs": ["workout_split", "cardio_routine"],
        "cost_per_run": 0.02
    },
    "diet_plan": {
        "name": "Diet Planner Agent",
        "description": "Designs tailored daily macro profiles and nutritional meals.",
        "inputs": ["daily_calories", "food_preference"],
        "outputs": ["meal_plan", "macros"],
        "cost_per_run": 0.015
    },
    "cost_estimator": {
        "name": "Fitness Cost Estimator Agent",
        "description": "Estimates monthly gym membership, supplementation, and groceries cost.",
        "inputs": ["budget", "meal_plan"],
        "outputs": ["monthly_cost", "cost_breakdown", "expected_results"],
        "cost_per_run": 0.005
    },

    # Scenario 2: Dream Home
    "affordability_checker": {
        "name": "Affordability Agent",
        "description": "Computes mortgage eligibility limits and EMIs.",
        "inputs": ["city", "budget", "loan"],
        "outputs": ["max_affordable_price", "monthly_emi"],
        "cost_per_run": 0.01
    },
    "construction_estimator": {
        "name": "Construction Estimator Agent",
        "description": "Estimates structural and engineering building fees.",
        "inputs": ["land_size", "home_type"],
        "outputs": ["construction_cost", "construction_formula"],
        "cost_per_run": 0.015
    },
    "interior_estimator": {
        "name": "Interior Designer Agent",
        "description": "Estimates interior materials, finishes, and decoration costs.",
        "inputs": ["land_size", "interior_style"],
        "outputs": ["interior_cost", "interior_formula"],
        "cost_per_run": 0.01
    },
    "financial_summary": {
        "name": "Financial Summarizer Agent",
        "description": "Tallies maintenance, repairs, and financial risk limits.",
        "inputs": ["construction_cost", "interior_cost", "max_affordable_price"],
        "outputs": ["monthly_expenses", "future_cost", "risk_notes", "total_estimated_cost"],
        "cost_per_run": 0.005
    },

    # Scenario 3: Smart Travel Planner
    "flight_search": {
        "name": "Flight Search Agent",
        "description": "Queries flight options and prices.",
        "inputs": ["origin", "destination", "passengers", "transport_selector", "custom_transport_mode"],
        "outputs": ["cheapest_flight_cost", "distance", "duration", "selected_transport", "transport_formula", "transfers", "route_type", "route_path"],
        "cost_per_run": 0.014
    },
    "hotel_search": {
        "name": "Hotel Search Agent",
        "description": "Queries hotel bookings and rates.",
        "inputs": ["destination", "days", "passengers", "hotel_class", "food_class"],
        "outputs": ["avg_nightly_cost", "hotel_total_cost", "hotel_rating", "hotel_formula", "food_total_cost", "food_formula"],
        "cost_per_run": 0.014
    },
    "weather": {
        "name": "Weather Forecast Agent",
        "description": "Queries weather conditions for trip dates.",
        "inputs": ["destination"],
        "outputs": ["weather_forecast", "packing_suggestions"],
        "cost_per_run": 0.005
    },
    "budget_calculator": {
        "name": "Travel Budget Agent",
        "description": "Totals costs and evaluates budget status.",
        "inputs": ["cheapest_flight_cost", "hotel_total_cost", "food_total_cost", "budget", "selected_transport", "passengers", "days"],
        "outputs": ["total_trip_cost", "is_within_budget", "remaining_budget", "local_travel_cost", "local_travel_formula", "confidence_score", "confidence_level", "confidence_desc"],
        "cost_per_run": 0.008
    },
    "trip_planner": {
        "name": "Trip Planner Agent",
        "description": "Synthesizes flights, hotels, and weather into an itinerary.",
        "inputs": ["destination", "source", "days", "selected_transport"],
        "outputs": ["daily_itinerary"],
        "cost_per_run": 0.02
    },

    # Scenario 4: University Finder
    "university_search": {
        "name": "University Search Agent",
        "description": "Shortlists universities based on preferences.",
        "inputs": ["country", "course", "budget"],
        "outputs": ["shortlisted_universities", "tuition_fees"],
        "cost_per_run": 0.012
    },
    "eligibility": {
        "name": "Eligibility Checker Agent",
        "description": "Checks GPA, test scores, and prerequisites.",
        "inputs": ["shortlisted_universities", "cgpa", "marks", "entrance"],
        "outputs": ["admission_chance", "eligibility_status"],
        "cost_per_run": 0.01
    },
    "scholarship_checker": {
        "name": "Scholarship Checker Agent",
        "description": "Finds academic scholarships and waivers.",
        "inputs": ["shortlisted_universities", "cgpa"],
        "outputs": ["scholarships", "waiver_amount"],
        "cost_per_run": 0.025
    },
    "admission_planner": {
        "name": "Admission Planner Agent",
        "description": "Drafts timelines and maps placement goals.",
        "inputs": ["placement_goal", "shortlisted_universities"],
        "outputs": ["admission_timeline", "placement_outlook"],
        "cost_per_run": 0.01
    },

    # Scenario 5: Financial Life Planner
    "expense_tracking": {
        "name": "Expense Tracker Agent",
        "description": "Audits ledger cash flows and debt servicing ratios.",
        "inputs": ["income", "expenses", "debt"],
        "outputs": ["monthly_surplus", "debt_status"],
        "cost_per_run": 0.008
    },
    "budgeting": {
        "name": "Budget Optimizer Agent",
        "description": "Determines emergency targets and budget allocations.",
        "inputs": ["monthly_surplus", "goal"],
        "outputs": ["savings_allocation", "emergency_fund"],
        "cost_per_run": 0.01
    },
    "investment": {
        "name": "Investment Advisor Agent",
        "description": "Suggests compound investment splits based on risk.",
        "inputs": ["savings_allocation", "risk"],
        "outputs": ["investment_split", "expected_returns"],
        "cost_per_run": 0.025
    },
    "goal_advisor": {
        "name": "Goal Advisor Agent",
        "description": "Projects future value and maps risk timelines.",
        "inputs": ["expected_returns", "timeline", "savings_allocation", "lifestyle"],
        "outputs": ["goal_probability", "risk_analysis", "future_value_projection"],
        "cost_per_run": 0.03
    }
}

# Individual agent action mock functions
async def run_triage(inputs: dict) -> dict:
    patient_name = inputs.get("patient_name", "Anonymous Patient")
    symptoms = inputs.get("symptoms", "chest pain, shortness of breath")
    vitals = inputs.get("vitals", "BP: 145/95, HR: 110, Temp: 37.1")
    
    severity = "Red (Critical)" if "chest" in symptoms.lower() or "shortness" in symptoms.lower() or "breath" in symptoms.lower() or "unconscious" in symptoms.lower() else "Yellow (Urgent)"
    diagnosis = "Potential Acute Coronary Syndrome" if severity == "Red (Critical)" else "Moderate Respiratory Distress"
    
    return {
        "severity_level": severity,
        "preliminary_diagnosis": f"Triage Alert for {patient_name}: {diagnosis} - immediate monitoring suggested. Patient reported: '{symptoms}' with vitals: {vitals}."
    }

async def run_doctor_assignment(inputs: dict) -> dict:
    patient_name = inputs.get("patient_name", "the patient")
    severity = inputs.get("severity_level", "Red (Critical)")
    
    doctor = "Dr. Sarah Jenkins (Cardiologist)" if "Red" in severity else "Dr. Marcus Vance (Emergency Physician)"
    room = "Emergency Resuscitation Bay 4" if "Red" in severity else "Urgent Care Unit Room 12"
    
    return {
        "assigned_doctor": doctor,
        "treatment_room": room,
        "doctor_assignment_summary": f"Assigned specialist {doctor} to {patient_name} in {room}."
    }

async def run_lab(inputs: dict) -> dict:
    patient_name = inputs.get("patient_name", "the patient")
    doctor = inputs.get("assigned_doctor", "Dr. Sarah Jenkins (Cardiologist)")
    symptoms = inputs.get("symptoms", "")
    
    results = f"ECG and blood panels run for {patient_name}. Troponin level: 0.18 ng/mL (highly elevated)." if "chest" in symptoms.lower() else f"Standard metabolic panels run for {patient_name}. Normal limits."
    return {
        "lab_results": f"Lab Coordinator report: {results} Authorized by {doctor}.",
        "critical_vitals": "O2 Saturation: 94%, heart rate: 104 bpm."
    }

async def run_insurance(inputs: dict) -> dict:
    patient_name = inputs.get("patient_name", "the patient")
    ins_provider = inputs.get("insurance", "Standard Insurance")
    results = inputs.get("lab_results", "")
    
    status = "Pre-Approved (Emergency Waiver Active)" if "elevated" in results or "ECG" in results else "Approved (Standard In-Network Copay)"
    copay = 150.00 if "Emergency" in status else 250.00
    
    return {
        "coverage_status": f"Insurance verification complete for {patient_name}. Policy verified with provider: {ins_provider}. Status: {status}.",
        "copay_amount": copay
    }

async def run_payment(inputs: dict) -> dict:
    patient_name = inputs.get("patient_name", "the patient")
    copay = float(inputs.get("copay_amount", 150.00))
    budget = float(inputs.get("budget", 500.00))
    
    status = "Successful" if budget >= copay else "Failed - Insufficient Patient Funds"
    receipt = f"REC-{random.randint(10000, 99999)}"
    
    return {
        "transaction_status": status,
        "receipt_id": receipt,
        "charged_amount": copay,
        "payment_summary": f"Charged copay of ${copay} to patient {patient_name} against budget limit of ${budget}. Status: {status} (Receipt {receipt})."
    }

async def run_notification(inputs: dict) -> dict:
    patient_name = inputs.get("patient_name", "the patient")
    status = inputs.get("transaction_status", "Successful")
    doctor = inputs.get("assigned_doctor", "Dr. Sarah Jenkins")
    receipt = inputs.get("receipt_id", "REC-XXXX")
    
    return {
        "sms_status": f"SMS sent to primary emergency contact: 'Patient {patient_name} admitted, under care of {doctor}. Copay receipt {receipt}: {status}.'",
        "pager_alert_status": f"Cardiology ICU team alerted for {patient_name}. Room preparation complete."
    }

async def run_university_search(inputs: dict) -> dict:
    s_name = inputs.get("student_name", "Student")
    course = inputs.get("course", "Computer Science")
    country = inputs.get("target_country", "USA")
    budget = inputs.get("budget", "$50000")
    
    unis = [f"University of {country} ({course})", f"Elite Tech {country}", f"Global Institute ({course})"]
    return {
        "shortlisted_universities": unis,
        "tuition_fees": f"Average fees: {budget}/yr. Fits target budget for {s_name}."
    }

async def run_eligibility(inputs: dict) -> dict:
    s_name = inputs.get("student_name", "Student")
    unis = inputs.get("shortlisted_universities", ["MIT"])
    cgpa = float(inputs.get("cgpa", 3.9))
    
    status = "Eligible for Direct Admission" if cgpa >= 3.5 else "Conditional Admission (Prerequisite Required)"
    return {
        "eligibility_status": f"{status} for {s_name} at {unis[0]}. Student GPA of {cgpa} parsed.",
        "recommended_major": inputs.get("course", "Computer Science")
    }

async def run_document_validation(inputs: dict) -> dict:
    s_name = inputs.get("student_name", "Student")
    course = inputs.get("course", "Computer Science")
    return {
        "verification_status": f"Academic transcripts verified for {s_name}. Statement of Purpose for {course} validated against registrar standards.",
        "plagiarism_score": "Plagiarism check passed: 2% similarity index."
    }

async def run_submission(inputs: dict) -> dict:
    s_name = inputs.get("student_name", "Student")
    course = inputs.get("course", "Computer Science")
    app_id = f"APP-{random.randint(100000, 999999)}"
    return {
        "application_id": app_id,
        "submission_timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "submission_summary": f"Application {app_id} successfully submitted to admissions board for student {s_name} ({course})."
    }

async def run_camera(inputs: dict) -> dict:
    city = inputs.get("city", "City Grid")
    time_val = inputs.get("time", "12:00")
    level = inputs.get("traffic_level", "Medium")
    
    cars = random.randint(75, 99) if level.lower() == "high" else (random.randint(45, 74) if level.lower() == "medium" else random.randint(10, 44))
    return {
        "vehicle_count": cars,
        "congestion_level": level,
        "camera_log": f"Active video stream in {city} at {time_val} showing {cars} vehicles/min. Congestion: {level}."
    }

async def run_prediction(inputs: dict) -> dict:
    city = inputs.get("city", "City Grid")
    level = inputs.get("congestion_level", "Medium")
    count = inputs.get("vehicle_count", 80)
    
    prob = 0.90 if level.lower() == "high" else (0.50 if level.lower() == "medium" else 0.15)
    delay = int(count * 0.2)
    return {
        "bottleneck_probability": prob,
        "delay_estimate_mins": delay,
        "prediction_summary": f"Traffic Predictor logs bottleneck risk in {city} at {prob*100}% with estimated delays of +{delay} mins."
    }

async def run_signal_control(inputs: dict) -> dict:
    city = inputs.get("city", "City Grid")
    prob = inputs.get("bottleneck_probability", 0.85)
    ext = int(prob * 50)
    return {
        "green_phase_extension_secs": ext,
        "timing_plan": f"Plan Alpha-Grid: Extended green to {ext}s on main corridor in {city}."
    }

async def run_emergency_routing(inputs: dict) -> dict:
    city = inputs.get("city", "City Grid")
    plan = inputs.get("timing_plan", "Plan Alpha-Grid")
    return {
        "optimal_route": f"5th Ave Bypass -> Broadway Main (Green corridor active in {city})",
        "dispatch_status": f"Optimal dispatch route pushed to emergency HUD in {city} using grid sync {plan}."
    }

async def run_expense_tracking(inputs: dict) -> dict:
    income = float(inputs.get("income", 5000.0))
    expense = float(inputs.get("monthly_expense", 3000.0))
    return {
        "spending_by_category": {
            "Housing & Rent": expense * 0.5,
            "Dining & Essentials": expense * 0.3,
            "Subscriptions & Misc": expense * 0.2
        },
        "total_monthly_spend": expense,
        "expense_tracking_summary": f"Analyzed ledger. Monthly income: ${income}, Total spending: ${expense}."
    }

async def run_budgeting(inputs: dict) -> dict:
    income = float(inputs.get("income", 5000.0))
    expense = float(inputs.get("monthly_expense", 3000.0))
    allowance = income - expense
    
    deviations = []
    if expense > income:
        deviations.append(f"Expenses of ${expense} exceed monthly income of ${income} by ${expense - income}!")
    else:
        deviations.append(f"Spending within bounds. Monthly allowance surplus: ${allowance}")
        
    return {
        "budget_deviations": deviations,
        "remaining_allowance": allowance
    }

async def run_investment(inputs: dict) -> dict:
    goal = inputs.get("goal", "Retirement")
    allowance = float(inputs.get("remaining_allowance", 1850.00))
    
    allocation = "80% Equity Index Funds, 20% Treasury bonds" if allowance > 1000 else "100% High-Yield Savings & Cash equivalents"
    return {
        "portfolio_allocation": allocation,
        "expected_annual_return": "7.5% - 8.2% per annum",
        "investment_summary": f"To reach goal '{goal}', allocate remaining allowance of ${allowance} into {allocation}."
    }

async def run_fraud_detection(inputs: dict) -> dict:
    expense = float(inputs.get("monthly_expense", 3000.0))
    risk = 0.02 if expense < 10000 else 0.12
    return {
        "fraud_risk_score": risk,
        "suspicious_flags": [],
        "security_status": f"Transaction validation checks completed. Security status: Secured. Risk factor: {risk}."
    }

# CITY COORDINATES FOR GEOLOCATION
CITY_COORDINATES = {
    "Delhi": (28.6139, 77.2090),
    "Mumbai": (19.0760, 72.8777),
    "Patna": (25.5941, 85.1376),
    "Jamshedpur": (22.8046, 86.2029),
    "New York": (40.7128, -74.0060),
    "Paris": (48.8566, 2.3522),
    "Dubai": (25.2048, 55.2708),
    "London": (51.5074, -0.1278),
    "Tokyo": (35.6762, 139.6503),
    "Bangalore": (12.9716, 77.5946),
    "Kolkata": (22.5726, 88.3639),
    "Chennai": (13.0827, 80.2707)
}

def stable_hash(s: str) -> int:
    h = 5381
    for char in s:
        h = ((h << 5) + h) + ord(char)
    return h & 0xFFFFFFFF

def resolve_city_coords_and_region(city_name: str):
    name_clean = city_name.strip().lower()
    for standard_name, coords in CITY_COORDINATES.items():
        if standard_name.lower() == name_clean:
            if standard_name in ["Delhi", "Mumbai", "Patna", "Jamshedpur", "Bangalore", "Kolkata", "Chennai", "Tokyo", "Dubai"]:
                region = "Asia"
            elif standard_name in ["London", "Paris"]:
                region = "Europe"
            else:
                region = "North America"
            return coords, region, standard_name
            
    # Stable fallback
    h = stable_hash(name_clean)
    lat = ((h % 12000) / 100.0) - 60.0
    lon = (((h // 12000) % 36000) / 100.0) - 180.0
    
    if -30 <= lon <= 60:
        region = "Europe"
    elif -120 <= lon <= -30:
        region = "North America"
    else:
        region = "Asia"
    return (lat, lon), region, city_name.strip().title()

def calculate_haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371.0 # Earth radius in km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c

def compute_transport_mode_details(mode: str, distance: float, is_ocean: bool, passengers: int, train_class: str = "Standard", days: int = 5):
    # Apply winding factors to straight-line distance
    if mode in ["Car", "Bus", "Taxi", "Auto", "Bike", "Bicycle", "Walking"]:
        winding = 1.15
        route_type = "Road Route"
    elif mode in ["Train", "Metro"]:
        winding = 1.10
        route_type = "Rail Route"
    elif mode in ["Ferry", "Cruise"]:
        winding = 1.05
        route_type = "Waterway Route"
    else:
        winding = 1.0
        route_type = "Airway Route"
        
    actual_distance = distance * winding

    # 1. Mode Validation
    if is_ocean:
        if mode not in ["Flight", "Cruise", "Ferry", "Helicopter"]:
            return False, f"Mode {mode} is impossible across oceans", 0, 0, "", 0, ""
        if mode == "Ferry" and actual_distance > 300:
            return False, f"Ferry is impossible for long-distance ocean crossing (>300 km)", 0, 0, "", 0, ""
        if mode == "Helicopter" and actual_distance > 800:
            return False, f"Helicopter range exceeded (>800 km)", 0, 0, "", 0, ""
    else:
        # Land constraints
        if mode == "Walking" and actual_distance > 50:
            return False, f"Walking is impossible for distances >50 km (requested {actual_distance:.1f} km)", 0, 0, "", 0, ""
        if mode == "Bicycle" and actual_distance > 150:
            return False, f"Bicycle is impossible for distances >150 km (requested {actual_distance:.1f} km)", 0, 0, "", 0, ""
        if mode == "Metro" and actual_distance > 150:
            return False, f"Metro transit is impossible for distances >150 km (requested {actual_distance:.1f} km)", 0, 0, "", 0, ""
        if mode == "Auto" and actual_distance > 100:
            return False, f"Auto-rickshaw is impossible for distances >100 km (requested {actual_distance:.1f} km)", 0, 0, "", 0, ""
        if mode == "Taxi" and actual_distance > 500:
            return False, f"Taxi is impossible for distances >500 km (requested {actual_distance:.1f} km)", 0, 0, "", 0, ""
        if mode == "Bus" and actual_distance > 1000:
            return False, f"Bus is impossible for distances >1000 km (requested {actual_distance:.1f} km)", 0, 0, "", 0, ""
        if mode == "Car" and actual_distance > 2000:
            return False, f"Car road trip is impossible for distances >2000 km (requested {actual_distance:.1f} km)", 0, 0, "", 0, ""
        if mode == "Bike" and actual_distance > 1000:
            return False, f"Motorbike trip is impossible for distances >1000 km (requested {actual_distance:.1f} km)", 0, 0, "", 0, ""
        if mode == "Train" and actual_distance > 3000:
            return False, f"Train is impossible for distances >3000 km (requested {actual_distance:.1f} km)", 0, 0, "", 0, ""
        if mode == "Helicopter" and actual_distance > 800:
            return False, f"Helicopter range exceeded (>800 km)", 0, 0, "", 0, ""
        if mode == "Ferry" and actual_distance > 300:
            return False, f"Ferry is impossible for land routes without water bodies (>300 km)", 0, 0, "", 0, ""
        if mode == "Flight" and actual_distance < 150:
            return False, f"Flight is impractical for short distances <150 km (requested {actual_distance:.1f} km)", 0, 0, "", 0, ""
        if mode == "Cruise" and actual_distance < 200:
            return False, f"Cruise is impractical for short distances <200 km (requested {actual_distance:.1f} km)", 0, 0, "", 0, ""
            
    # 2. Duration, Cost, Formula, Transfers
    if mode == "Flight":
        duration = (actual_distance / 800.0) + 3.0 # +3h airport overhead
        ticket_cost = 80.0 + 0.12 * actual_distance
        cost = ticket_cost * passengers
        formula = f"${ticket_cost:.2f} x {passengers} passengers"
        transfers = 1 if actual_distance > 4000 else 0
        route_type = "Air Route"
    elif mode == "Train":
        duration = (actual_distance / 90.0)
        class_mults = {"Budget": 0.5, "Standard": 1.0, "Premium": 1.8, "Luxury": 3.5}
        mult = class_mults.get(train_class, 1.0)
        base_fare = 15.0 + 0.04 * actual_distance
        cost = base_fare * mult * passengers
        formula = f"${base_fare * mult:.2f} x {passengers} passengers"
        transfers = int(actual_distance / 800)
        route_type = "High-speed Rail"
    elif mode == "Bus":
        duration = (actual_distance / 60.0)
        seat_cost = 5.0 + 0.02 * actual_distance
        cost = seat_cost * passengers
        formula = f"${seat_cost:.2f} x {passengers} passengers"
        transfers = int(actual_distance / 400)
        route_type = "Expressway Bus Route"
    elif mode == "Car":
        duration = (actual_distance / 70.0)
        fuel = 0.07 * actual_distance
        toll = 0.015 * actual_distance
        cost = fuel + toll
        formula = f"${fuel:.2f} fuel + ${toll:.2f} toll"
        transfers = 0
        route_type = "National Highway"
    elif mode == "Bike":
        duration = (actual_distance / 50.0)
        fuel = 0.04 * actual_distance * math.ceil(passengers / 2.0)
        cost = fuel
        formula = f"${fuel:.2f} fuel"
        transfers = 0
        route_type = "Scenic Road Route"
    elif mode == "Taxi":
        duration = (actual_distance / 65.0)
        base = 3.50
        dist_cost = 0.60 * actual_distance
        cost = base + dist_cost
        formula = f"${base:.2f} base + ${dist_cost:.2f} distance"
        transfers = 0
        route_type = "Point-to-Point Cab"
    elif mode == "Metro":
        duration = (actual_distance / 40.0)
        fare = 1.50 + 0.05 * actual_distance
        cost = fare * passengers
        formula = f"${fare:.2f} station fare x {passengers} passengers"
        transfers = int(actual_distance / 20)
        route_type = "Rapid Transit System"
    elif mode == "Auto":
        duration = (actual_distance / 30.0)
        dist_cost = 1.00 + 0.35 * actual_distance
        cost = dist_cost
        formula = f"${dist_cost:.2f} distance fare"
        transfers = 0
        route_type = "Local Auto Route"
    elif mode == "Walking":
        duration = (actual_distance / 5.0)
        cost = 0.0
        formula = "Free"
        transfers = 0
        route_type = "Pedestrian Pathway"
    elif mode == "Ferry":
        duration = (actual_distance / 25.0)
        ticket = 12.00 + 0.15 * actual_distance
        cost = ticket * passengers
        formula = f"${ticket:.2f} ticket x {passengers} passengers"
        transfers = 0
        route_type = "Maritime Ferry Route"
    elif mode == "Cruise":
        duration = (actual_distance / 35.0) + 12.0
        package = 150.0 * days
        cost = package * passengers
        formula = f"${package:.2f} package x {passengers} passengers"
        transfers = 0
        route_type = "Luxury Cruise Voyage"
    elif mode == "Bicycle":
        duration = (actual_distance / 15.0)
        cost = 0.0
        formula = "Free"
        transfers = 0
        route_type = "Cycle Lane Network"
    elif mode == "Helicopter":
        duration = (actual_distance / 220.0)
        hourly_rate = 400.0
        cost = hourly_rate * duration
        formula = f"${hourly_rate:.2f}/hr x {duration:.2f} hr"
        transfers = 0
        route_type = "Aerial Corridor"
    else:
        return False, f"Unknown transport mode: {mode}", 0, 0, "", 0, ""

    return True, "", duration, cost, formula, transfers, route_type

def select_best_transport(distance: float, is_ocean: bool, passengers: int, train_class: str, selector: str, custom_mode: str, days: int = 5):
    all_modes = ["Flight", "Train", "Bus", "Car", "Bike", "Taxi", "Metro", "Auto", "Bicycle", "Walking", "Ferry", "Cruise", "Helicopter"]
    
    if selector == "Custom":
        is_val, reason, duration, cost, formula, transfers, rtype = compute_transport_mode_details(custom_mode, distance, is_ocean, passengers, train_class, days)
        if not is_val:
            return None, reason
        return {
            "mode": custom_mode,
            "distance": distance if custom_mode in ["Flight", "Cruise", "Helicopter"] else distance * (1.1 if custom_mode in ["Train", "Metro"] else 1.15),
            "duration": duration,
            "cost": cost,
            "formula": formula,
            "transfers": transfers,
            "route_type": rtype
        }, None

    valid_details = []
    for mode in all_modes:
        is_val, reason, duration, cost, formula, transfers, rtype = compute_transport_mode_details(mode, distance, is_ocean, passengers, train_class, days)
        if is_val:
            valid_details.append({
                "mode": mode,
                "distance": distance if mode in ["Flight", "Cruise", "Helicopter"] else distance * (1.1 if mode in ["Train", "Metro"] else 1.15),
                "duration": duration,
                "cost": cost,
                "formula": formula,
                "transfers": transfers,
                "route_type": rtype
            })
            
    if not valid_details:
        return None, "No valid transport mode could be found for this distance and geography."
        
    if selector == "Cheapest":
        valid_details.sort(key=lambda x: x["cost"])
    elif selector == "Fastest":
        valid_details.sort(key=lambda x: x["duration"])
    else: # Balanced or Auto Detect
        valid_details.sort(key=lambda x: x["cost"] + 50.0 * x["duration"])
        
    return valid_details[0], None

CITY_HOTEL_MULTIPLIERS = {
    "Paris": 1.5,
    "New York": 1.8,
    "London": 1.6,
    "Tokyo": 1.4,
    "Dubai": 1.7,
    "Delhi": 0.8,
    "Mumbai": 0.9,
    "Bangalore": 0.7,
    "Kolkata": 0.6,
    "Chennai": 0.6,
    "Patna": 0.4,
    "Jamshedpur": 0.4
}

def get_city_hotel_multiplier(city_name: str) -> float:
    name_clean = city_name.strip().title()
    if name_clean in CITY_HOTEL_MULTIPLIERS:
        return CITY_HOTEL_MULTIPLIERS[name_clean]
    h = stable_hash(name_clean.lower())
    return 0.5 + (h % 100) / 100.0

def get_hotel_details(city_name: str, hotel_class: str, nights: int):
    mult = get_city_hotel_multiplier(city_name)
    classes = {
        "Budget": {"base": 30.0, "stars": 2.5},
        "Standard": {"base": 70.0, "stars": 3.5},
        "Premium": {"base": 150.0, "stars": 4.3},
        "Luxury": {"base": 350.0, "stars": 4.8}
    }
    selected = classes.get(hotel_class, classes["Standard"])
    nightly_rate = round(selected["base"] * mult, 2)
    total_cost = round(nightly_rate * nights, 2)
    stars = selected["stars"]
    formula = f"${nightly_rate:.2f}/night x {nights} nights"
    return total_cost, stars, formula, nightly_rate

def get_food_details(city_name: str, food_class: str, passengers: int, days: int):
    mult = get_city_hotel_multiplier(city_name)
    mult = max(0.5, min(mult, 1.5))
    classes = {
        "Budget": 12.0,
        "Regular": 30.0,
        "Premium": 75.0
    }
    daily_cost_per_person = round(classes.get(food_class, classes["Regular"]) * mult, 2)
    total_food_cost = round(daily_cost_per_person * passengers * days, 2)
    formula = f"${daily_cost_per_person:.2f}/day x {passengers} travelers x {days} days"
    return total_food_cost, formula

def get_route_timeline_path(mode: str) -> List[str]:
    if mode == "Flight":
        return ["HOME", "Airport", "Flight", "Hotel"]
    elif mode == "Train":
        return ["HOME", "Railway Station", "Train Journey", "Hotel"]
    elif mode == "Bus":
        return ["HOME", "Bus Terminal", "Bus Journey", "Hotel"]
    elif mode in ["Car", "Bike", "Taxi", "Auto"]:
        return ["HOME", "Road Route", "Hotel"]
    elif mode == "Metro":
        return ["HOME", "Metro Station", "Metro Ride", "Hotel"]
    elif mode in ["Walking", "Bicycle"]:
        return ["HOME", "Trail / Path", "Hotel"]
    elif mode == "Ferry":
        return ["HOME", "Ferry Port", "Ferry Voyage", "Hotel"]
    elif mode == "Cruise":
        return ["HOME", "Cruise Port", "Cruise Voyage", "Hotel"]
    elif mode == "Helicopter":
        return ["HOME", "Heliport", "Helicopter Flight", "Hotel"]
    return ["HOME", "Transit", "Hotel"]

async def run_flight_search(inputs: dict) -> dict:
    if "error" in inputs:
        return {"error": inputs["error"]}
        
    src = inputs.get("source", "New York")
    dest = inputs.get("destination", "Paris")
    
    passengers = int(inputs.get("passengers", 2))
    transport_selector = inputs.get("transport_selector", "Auto Detect")
    custom_transport_mode = inputs.get("custom_transport_mode", "Flight")
    hotel_class = inputs.get("hotel_class", "Standard")
    days = int(inputs.get("days", 7))
    
    # Geolocate source and destination
    src_coords, src_region, src_clean = resolve_city_coords_and_region(src)
    dest_coords, dest_region, dest_clean = resolve_city_coords_and_region(dest)
    
    if src_clean == dest_clean:
        return {"error": f"Invalid route: Origin and Destination are the same city ({src_clean})."}
        
    distance = calculate_haversine_distance(src_coords[0], src_coords[1], dest_coords[0], dest_coords[1])
    is_ocean = (src_region != dest_region)
    
    details, err = select_best_transport(
        distance, is_ocean, passengers, hotel_class, transport_selector, custom_transport_mode, days
    )
    
    if err:
        return {"error": f"Impossible Route: {err}"}
        
    return {
        "cheapest_flight_cost": details["cost"],
        "distance": round(details["distance"], 1),
        "duration": round(details["duration"], 2),
        "selected_transport": details["mode"],
        "transport_formula": details["formula"],
        "transfers": details["transfers"],
        "route_type": details["route_type"],
        "passengers": passengers,
        "route_path": get_route_timeline_path(details["mode"])
    }

async def run_hotel_search(inputs: dict) -> dict:
    if "error" in inputs:
        return {"error": inputs["error"]}
        
    dest = inputs.get("destination", "Paris")
    days = int(inputs.get("days", 7))
    passengers = int(inputs.get("passengers", 2))
    hotel_class = inputs.get("hotel_class", "Standard")
    food_class = inputs.get("food_class", "Regular")
    
    hotel_cost, stars, hotel_formula, nightly_rate = get_hotel_details(dest, hotel_class, days)
    food_cost, food_formula = get_food_details(dest, food_class, passengers, days)
    
    return {
        "avg_nightly_cost": nightly_rate,
        "hotel_total_cost": hotel_cost,
        "hotel_rating": stars,
        "hotel_formula": hotel_formula,
        "food_total_cost": food_cost,
        "food_formula": food_formula
    }

async def run_weather(inputs: dict) -> dict:
    if "error" in inputs:
        return {"error": inputs["error"]}
        
    dest = inputs.get("destination", "Paris")
    h = stable_hash(dest.lower())
    weathers = [
        ("Sunny skies, 24°C - 29°C. Low humidity.", "Pack sunglasses, sunscreen, and light cotton clothes."),
        ("Mild wind with overcast skies, 15°C - 20°C.", "Pack a light jacket, sweater, and comfortable walking shoes."),
        ("Intermittent showers, 12°C - 17°C. Chance of rain: 75%.", "Pack an umbrella, rain jacket, and waterproof boots.")
    ]
    forecast, packing = weathers[h % len(weathers)]
    
    return {
        "weather_forecast": forecast,
        "packing_suggestions": packing
    }

async def run_budget_calculator(inputs: dict) -> dict:
    if "error" in inputs:
        return {"error": inputs["error"]}
        
    flight = float(inputs.get("cheapest_flight_cost", 350.00))
    hotel_total = float(inputs.get("hotel_total_cost", 490.00))
    food_total = float(inputs.get("food_total_cost", 210.00))
    max_budget = float(inputs.get("budget", 2000.00))
    
    selected_transport = inputs.get("selected_transport", "Flight")
    passengers = int(inputs.get("passengers", 2))
    days = int(inputs.get("days", 7))
    
    # Calculate local travel cost dynamically
    if selected_transport in ["Taxi"]:
        local_travel_cost = 15.0 # flat fee, transfers already covered
    elif selected_transport in ["Metro", "Auto", "Bus"]:
        local_travel_cost = round(3.0 * passengers * days, 2)
    elif selected_transport in ["Walking", "Bicycle"]:
        local_travel_cost = 0.0
    elif selected_transport in ["Car", "Bike"]:
        local_travel_cost = 0.0 # covered by car fuel
    else: # Flight, Train, Cruise, Ferry, Helicopter (transfers to/from airport/station/port)
        local_travel_cost = round(8.0 * passengers * days, 2)
        
    total = flight + hotel_total + food_total + local_travel_cost
    within = total <= max_budget
    remaining = max_budget - total
    
    # Confidence Engine mapping
    if selected_transport in ["Flight", "Train", "Bus", "Metro"]:
        confidence_score = 98
        confidence_level = "Live data"
        confidence_desc = f"Orchestrator cross-referenced live {selected_transport} timetables and booking APIs successfully."
    elif selected_transport in ["Cruise", "Ferry", "Helicopter"]:
        confidence_score = 91
        confidence_level = "Estimated"
        confidence_desc = "Fares and routes estimated based on current seasonal pricing and weather corridors."
    elif selected_transport in ["Car", "Bike", "Taxi", "Auto"]:
        confidence_score = 84
        confidence_level = "Estimated"
        confidence_desc = "Time and fuel estimates calculated using real-time highway traffic overlays."
    else: # Walking, Bicycle
        confidence_score = 75
        confidence_level = "Simulated"
        confidence_desc = "Pace and route generated through static topological sidewalk meshes."
        
    return {
        "total_trip_cost": round(total, 2),
        "is_within_budget": within,
        "remaining_budget": round(remaining, 2),
        "local_travel_cost": local_travel_cost,
        "local_travel_formula": f"${local_travel_cost/max(1, passengers * days):.2f}/day x {passengers} travelers x {days} days" if local_travel_cost > 0 else "Free",
        "confidence_score": confidence_score,
        "confidence_level": confidence_level,
        "confidence_desc": confidence_desc,
        "budget_summary": f"Total trip cost: ${total:.2f} vs budget of ${max_budget:.2f}."
    }

async def run_trip_planner(inputs: dict) -> dict:
    if "error" in inputs:
        return {"error": inputs["error"]}
        
    src = inputs.get("source", "New York")
    dest = inputs.get("destination", "Paris")
    days = int(inputs.get("days", 7))
    selected_transport = inputs.get("selected_transport", "Flight")
    
    itinerary = [
        f"Day 1: Arrive in {dest} via {selected_transport}. Check in to hotel and settle in.",
    ]
    for i in range(1, min(days - 1, 5)):
        itinerary.append(f"Day {i+1}: Local exploration and sightseeing in {dest}.")
    if days > 6:
        itinerary.append(f"Days 6-{days-1}: Excursions outside {dest} and cultural activities.")
    if days > 1:
        itinerary.append(f"Day {days}: Check out of hotel. Depart {dest} back to {src} via {selected_transport}.")
        
    return {
        "daily_itinerary": itinerary,
        "trip_planner_summary": f"Travel itinerary drafted from {src} to {dest} for {days} days duration."
    }


async def run_body_analysis(inputs: dict) -> dict:
    age = int(inputs.get("age", 25))
    gender = inputs.get("gender", "Male")
    height = float(inputs.get("height", 175))
    weight = float(inputs.get("weight", 75))
    goal = inputs.get("goal", "Lose Weight")
    
    height_m = height / 100.0
    bmi = round(weight / (height_m * height_m), 1)
    
    bmr = 10 * weight + 6.25 * height - 5 * age + (5 if gender.lower() == "male" else -161)
    daily_calories = int(bmr * 1.375)
    if "lose" in goal.lower():
        daily_calories -= 500
        physique = "Lean & Athletic"
    elif "gain" in goal.lower() or "bulk" in goal.lower():
        daily_calories += 400
        physique = "Muscular & Bulked"
    else:
        physique = "Toned & Conditioned"
        
    return {
        "bmi": bmi,
        "daily_calories": daily_calories,
        "target_physique": physique
    }

async def run_workout_plan(inputs: dict) -> dict:
    days = int(inputs.get("workout_days", 4))
    equipment = inputs.get("equipment", "Gym")
    physique = inputs.get("target_physique", "Lean & Athletic")
    
    if days >= 5:
        split = "5-Day Push/Pull/Legs + Upper/Lower"
    elif days >= 4:
        split = "4-Day Upper/Lower Split"
    else:
        split = "3-Day Full Body Workout Split"
        
    cardio = "20-min HIIT cardiovascular routing post-workout" if "Lean" in physique else "15-min low-intensity steady-state (LISS) warm-up"
    
    return {
        "workout_split": f"Customized {split} optimized for '{physique}' using {equipment} equipment.",
        "cardio_routine": cardio
    }

async def run_diet_plan(inputs: dict) -> dict:
    calories = int(inputs.get("daily_calories", 2000))
    pref = inputs.get("food_preference", "Non-Veg")
    
    protein = int(calories * 0.35 / 4)
    carbs = int(calories * 0.40 / 4)
    fats = int(calories * 0.25 / 9)
    
    if "veg" in pref.lower():
        meals = "Breakfast: Oatmeal with protein, Lunch: Paneer with brown rice & salad, Dinner: Lentil soup with tofu."
    else:
        meals = "Breakfast: Scrambled eggs with toast, Lunch: Grilled chicken breast with sweet potatoes, Dinner: Baked salmon with quinoa."
        
    return {
        "meal_plan": meals,
        "macros": f"P: {protein}g | C: {carbs}g | F: {fats}g"
    }

async def run_cost_estimator(inputs: dict) -> dict:
    gym_fee = 1500
    supplements = 2000
    diet_groceries = 3500
    total = gym_fee + supplements + diet_groceries
    
    return {
        "monthly_cost": total,
        "cost_breakdown": f"Gym Membership: ₹{gym_fee}/mo, Supplements (Whey/Creatine): ₹{supplements}/mo, Premium Groceries: ₹{diet_groceries}/mo.",
        "expected_results": "Expected muscle gain of 0.5kg/month or fat loss of 1.5kg/month."
    }

async def run_affordability_checker(inputs: dict) -> dict:
    city = inputs.get("city", "Mumbai")
    budget = float(inputs.get("budget", 10000000))
    loan_requested = inputs.get("loan", "Yes")
    
    if loan_requested.lower() == "yes":
        max_home_price = budget * 1.25
        emi = round((max_home_price * 0.8 * 0.08) / 12, 2)
    else:
        max_home_price = budget
        emi = 0.0
        
    return {
        "max_affordable_price": max_home_price,
        "monthly_emi": emi
    }

async def run_construction_estimator(inputs: dict) -> dict:
    land_size = float(inputs.get("land_size", 1200))
    home_type = inputs.get("home_type", "Villa")
    
    rate_per_sqft = 1800 if "villa" in home_type.lower() else (1400 if "apartment" in home_type.lower() else 1600)
    construction_cost = land_size * rate_per_sqft
    
    return {
        "construction_cost": construction_cost,
        "construction_formula": f"{land_size:.0f} sqft land x ₹{rate_per_sqft}/sqft basic structural rate"
    }

async def run_interior_estimator(inputs: dict) -> dict:
    style = inputs.get("interior_style", "Modern Minimalist")
    land_size = float(inputs.get("land_size", 1200))
    
    rate_per_sqft = 600 if "minimal" in style.lower() else (1200 if "luxury" in style.lower() else 800)
    interior_cost = land_size * rate_per_sqft
    
    return {
        "interior_cost": interior_cost,
        "interior_formula": f"{land_size:.0f} sqft space x ₹{rate_per_sqft}/sqft details"
    }

async def run_financial_summary(inputs: dict) -> dict:
    max_price = float(inputs.get("max_affordable_price", 10000000))
    const_cost = float(inputs.get("construction_cost", 2000000))
    int_cost = float(inputs.get("interior_cost", 1000000))
    
    total_needed = const_cost + int_cost
    monthly_maintenance = max_price * 0.001
    future_repairs = total_needed * 0.05
    
    risk_notes = "Debt-to-Income DTI ratio is within healthy parameters (DTI < 38%)."
    if total_needed > max_price:
        risk_notes = "Warning: Total construction and interior cost exceeds your affordable home limit! Consider optimizing land size or material styles."
        
    return {
        "monthly_expenses": monthly_maintenance,
        "future_cost": future_repairs,
        "risk_notes": risk_notes,
        "total_estimated_cost": total_needed
    }

async def run_university_search(inputs: dict) -> dict:
    country = inputs.get("country", "USA")
    course = inputs.get("course", "Computer Science")
    budget = float(inputs.get("budget", 40000))
    
    if "usa" in country.lower():
        unis = ["Stanford University", "University of California, Berkeley", "San Jose State University"]
        tuition = [55000, 44000, 22000]
    elif "uk" in country.lower() or "united kingdom" in country.lower():
        unis = ["University of Oxford", "Imperial College London", "University of Manchester"]
        tuition = [38000, 32000, 24000]
    else:
        unis = [f"National University of {country}", f"Elite Tech {country}", f"Global Institute {country}"]
        tuition = [budget * 0.9, budget * 0.7, budget * 0.5]
        
    return {
        "shortlisted_universities": unis,
        "tuition_fees": tuition
    }

async def run_eligibility(inputs: dict) -> dict:
    cgpa = float(inputs.get("cgpa", 3.8))
    marks = float(inputs.get("marks", 90))
    entrance = inputs.get("entrance", "GRE: 320")
    
    chance = "High (85% acceptance probability)" if cgpa >= 3.8 or marks >= 92 else ("Medium (50% acceptance probability)" if cgpa >= 3.4 else "Low (20% acceptance probability)")
    status = "Direct admission matches academic prerequisites." if cgpa >= 3.4 else "Conditional admission. Additional academic bridges or English language tests required."
    
    return {
        "admission_chance": chance,
        "eligibility_status": status
    }

async def run_scholarship_checker(inputs: dict) -> dict:
    cgpa = float(inputs.get("cgpa", 3.8))
    
    waiver = 0.0
    if cgpa >= 3.9:
        waiver = 15000.0
        schol = "Presidential Academic Scholarship (75% Tuition Waiver)"
    elif cgpa >= 3.5:
        waiver = 7500.0
        schol = "International Dean Merit Fellowship (25% Tuition Waiver)"
    else:
        schol = "Need-based Institutional Aid grants (No academic waivers)"
        
    return {
        "scholarships": schol,
        "waiver_amount": waiver
    }

async def run_admission_planner(inputs: dict) -> dict:
    goal = inputs.get("placement_goal", "SDE at Big Tech")
    timeline = "Application Deadline: Jan 15 | Interview Rounds: Feb 20 | Admission Offer Letters: March 15 | Visa Filing: May 1."
    outlook = f"92% Placement Rate. Alumnus network shows direct recruiting channels at Google, Meta, and Apple for candidates target goal '{goal}'."
    
    return {
        "admission_timeline": timeline,
        "placement_outlook": outlook
    }

async def run_expense_tracking(inputs: dict) -> dict:
    income = float(inputs.get("income", 8000))
    expense = float(inputs.get("expenses", 4000))
    debt = float(inputs.get("debt", 500))
    
    surplus = income - expense - debt
    return {
        "monthly_surplus": surplus,
        "debt_status": f"Debt servicing takes {(debt/income*100):.1f}% of income. Status: Healthy debt ratio."
    }

async def run_budgeting(inputs: dict) -> dict:
    surplus = float(inputs.get("monthly_surplus", 3500))
    
    needs = surplus * 0.5
    wants = surplus * 0.3
    savings = surplus * 0.2
    emergency_target = 6 * (surplus * 0.8)
    
    return {
        "savings_allocation": savings,
        "emergency_fund": emergency_target
    }

async def run_investment(inputs: dict) -> dict:
    risk = inputs.get("risk", "Medium")
    
    if risk.lower() == "high":
        split = "80% Equity ETFs, 15% Crypto/REITs, 5% Cash reserves"
        apr = "9.5% APR"
    elif risk.lower() == "low":
        split = "30% Equities, 60% High-yield Government Bonds, 10% Cash reserves"
        apr = "5.2% APR"
    else:
        split = "60% Broad Index ETFs, 30% Fixed Income bonds, 10% cash/HYSA"
        apr = "7.8% APR"
        
    return {
        "investment_split": split,
        "expected_returns": apr
    }

async def run_goal_advisor(inputs: dict) -> dict:
    apr_str = inputs.get("expected_returns", "7.8% APR")
    timeline_yrs = float(inputs.get("timeline", 15))
    savings = float(inputs.get("savings_allocation", 700))
    
    apr = 0.078
    if "9.5" in apr_str:
        apr = 0.095
    elif "5.2" in apr_str:
        apr = 0.052
        
    pmt = savings * 12
    n = timeline_yrs
    r = apr
    if r > 0:
        future_value = pmt * (((1 + r)**n - 1) / r)
    else:
        future_value = pmt * n
        
    prob = 95 if timeline_yrs >= 10 else (80 if timeline_yrs >= 5 else 60)
    risk_analysis = "Timelines are well within compounding periods. Low risk of capitalization failure."
    
    return {
        "goal_probability": f"{prob}% chance of reaching target goals within timeline.",
        "risk_analysis": risk_analysis,
        "future_value_projection": future_value
    }


# Mapping of agent names to functions
AGENT_RUNNERS: Dict[str, Callable[[dict], Any]] = {
    # Scenario 1
    "body_analysis": run_body_analysis,
    "workout_plan": run_workout_plan,
    "diet_plan": run_diet_plan,
    "cost_estimator": run_cost_estimator,
    # Scenario 2
    "affordability_checker": run_affordability_checker,
    "construction_estimator": run_construction_estimator,
    "interior_estimator": run_interior_estimator,
    "financial_summary": run_financial_summary,
    # Scenario 3 (Travel)
    "flight_search": run_flight_search,
    "hotel_search": run_hotel_search,
    "weather": run_weather,
    "budget_calculator": run_budget_calculator,
    "trip_planner": run_trip_planner,
    # Scenario 4
    "university_search": run_university_search,
    "eligibility": run_eligibility,
    "scholarship_checker": run_scholarship_checker,
    "admission_planner": run_admission_planner,
    # Scenario 5
    "expense_tracking": run_expense_tracking,
    "budgeting": run_budgeting,
    "investment": run_investment,
    "goal_advisor": run_goal_advisor
}

async def execute_agent_node(agent_id: str, inputs: dict) -> dict:
    """Executes a single agent node by resolving its action runner."""
    # Find matching runner or use generic runner
    runner = AGENT_RUNNERS.get(agent_id)
    if runner:
        try:
            return await runner(inputs)
        except Exception as e:
            return {"error": f"Failed in agent execution: {str(e)}"}
    else:
        # Generic fallback for custom nodes
        node_name = agent_id.replace("_", " ").title()
        return {
            "status": "Completed",
            "output_description": f"Custom agent execution for '{node_name}' completed successfully.",
            "derived_payload": {
                "input_summary": list(inputs.keys()),
                "timestamp": time.time(),
                "confidence_score": round(random.uniform(0.85, 0.99), 3)
            }
        }

def parse_graph(nodes_json: str, edges_json: str) -> nx.DiGraph:
    """Parses JSON-serialized nodes and edges from React Flow format into a networkx DiGraph."""
    nodes = json.loads(nodes_json)
    edges = json.loads(edges_json)
    
    G = nx.DiGraph()
    for node in nodes:
        node_id = node.get("id")
        # Store metadata
        node_type = node.get("type", "agent")
        label = node.get("data", {}).get("label", node_id)
        # We can extract the actual agent template from the data
        agent_type = node.get("data", {}).get("agentType", node_id)
        G.add_node(node_id, type=node_type, label=label, agent_type=agent_type)
        
    for edge in edges:
        source = edge.get("source")
        target = edge.get("target")
        # Support conditional branch markers if any
        condition = edge.get("data", {}).get("condition", None)
        G.add_edge(source, target, condition=condition)
        
    return G

async def run_simulation_engine(nodes_json: str, edges_json: str, speed_multiplier: float = 1.0, initial_inputs: dict = None):
    """
    Executes a simulation run step-by-step, yielding progress events.
    Events will be streamed in real-time using server-sent events or websockets.
    """
    if initial_inputs is None:
        initial_inputs = {}
        
    try:
        G = parse_graph(nodes_json, edges_json)
    except Exception as e:
        yield {"type": "error", "message": f"Graph parsing failure: {str(e)}"}
        return

    # Check for cycles
    is_dag = nx.is_directed_acyclic_graph(G)
    if not is_dag:
        # Try to resolve, or warn
        yield {"type": "warning", "message": "Graph contains cycles. Simulation will proceed but results may loop."}
    
    # Track inputs and outputs per node
    node_outputs = {}
    
    # Track indegree count to see when a node is ready to run
    # For a standard topological run, we can run nodes whose dependencies are all resolved
    in_degrees = dict(G.in_degree())
    pending_nodes = list(G.nodes)
    running_nodes = set()
    completed_nodes = set()
    
    total_cost = 0.0
    start_time = time.time()
    
    # Stream initial graph state
    yield {
        "type": "init",
        "nodes": list(G.nodes),
        "edges": [{"source": u, "target": v} for u, v in G.edges]
    }
    
    # Main simulation event loop
    while pending_nodes or running_nodes:
        # Find nodes ready to run (in-degree is 0 in the subgraph of uncompleted nodes)
        ready_nodes = []
        for n in pending_nodes:
            # Check if all parents of n are completed
            parents = list(G.predecessors(n))
            if all(p in completed_nodes for p in parents):
                ready_nodes.append(n)
                
        # If no nodes are ready and we still have pending nodes, we might have a deadlock/cycle
        if not ready_nodes and not running_nodes and pending_nodes:
            yield {"type": "error", "message": "Simulation deadlock detected. Unresolved cyclic dependencies."}
            break
            
        # Launch ready nodes
        for node_id in ready_nodes:
            pending_nodes.remove(node_id)
            running_nodes.add(node_id)
            
            # Gather inputs for this node from its parents' outputs
            parents = list(G.predecessors(node_id))
            # Start with all global initial inputs so agents downstream can read name/course/etc.
            inputs_for_node = initial_inputs.copy()
            for p in parents:
                inputs_for_node.update(node_outputs.get(p, {}))
            
            node_data = G.nodes[node_id]
            agent_type = node_data.get("agent_type", node_id)
            agent_name = node_data.get("label", agent_type)
            
            # Send start running event
            yield {
                "type": "agent_start",
                "node_id": node_id,
                "agent_name": agent_name,
                "timestamp": time.time() - start_time
            }
            
            # We schedule the execution
            async def run_and_report(nid=node_id, atype=agent_type, aname=agent_name, inputs=inputs_for_node):
                # Calculate simulated processing delay
                metadata = AGENT_METADATA.get(atype, {})
                base_delay = random.uniform(1.0, 2.2)
                # Adjust by speed multiplier (1x speed = base_delay, 5x speed = base_delay / 5)
                delay = base_delay / max(0.1, speed_multiplier)
                
                await asyncio.sleep(delay)
                
                run_cost = metadata.get("cost_per_run", 0.01)
                
                t0 = time.time()
                try:
                    result = await execute_agent_node(atype, inputs)
                except Exception as ex:
                    result = {"error": str(ex)}
                elapsed = time.time() - t0 + delay
                
                return {
                    "node_id": nid,
                    "agent_name": aname,
                    "output": result,
                    "cost": run_cost,
                    "processing_time": elapsed
                }
            
            # In a fully concurrent system, we run them as tasks
            # To keep execution clean, we can create background coroutines
            task = asyncio.create_task(run_and_report())
            node_data["task"] = task

        # Check for completed tasks
        done_nodes = []
        for r_node in list(running_nodes):
            task = G.nodes[r_node].get("task")
            if task and task.done():
                res = task.result()
                node_id = res["node_id"]
                node_outputs[node_id] = res["output"]
                total_cost += res["cost"]
                
                running_nodes.remove(node_id)
                completed_nodes.add(node_id)
                done_nodes.append(res)
                
        for completed in done_nodes:
            yield {
                "type": "agent_complete",
                "node_id": completed["node_id"],
                "agent_name": completed["agent_name"],
                "output": completed["output"],
                "cost": completed["cost"],
                "processing_time": completed["processing_time"],
                "timestamp": time.time() - start_time
            }
            
        await asyncio.sleep(0.05)
        
    # Final statistics
    yield {
        "type": "finished",
        "total_cost": round(total_cost, 5),
        "total_time": round(time.time() - start_time, 2),
        "outputs": node_outputs
    }
