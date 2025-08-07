from datetime import datetime

# Example emission factors (kg CO2 per unit)
EMISSION_FACTORS = {
    'car': 0.21,         # per km
    'bus': 0.11,         # per km
    'train': 0.05,       # per km
    'flight': 0.15,      # per km
    'electricity': 0.475 # per kWh
}

def calculate_co2(activity_type, value):
    factor = EMISSION_FACTORS.get(activity_type, 0)
    return round(value * factor, 3)

def parse_date(date_str):
    return datetime.strptime(date_str, "%Y-%m-%d").date()