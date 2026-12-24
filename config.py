import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = "TIME MACHINE"
APP_TAGLINE = "AI-Powered Environmental Decision Intelligence & Future Simulation Platform"
CTA_TEXT = "Explore the future impact of your decisions."

PROJECT_CATEGORIES = [
    "Water and dams",
    "Construction and infrastructure",
    "Transportation",
    "Industrial development",
    "Agriculture",
    "Energy",
    "Urban development",
    "Environmental conservation",
    "Other",
]

EXAMPLE_DECISIONS = {
    "Dam on Godavari River (Jayakwadi Pilot)": {
        "project_name": "Jayakwadi Multi-Purpose Dam & Flow Regulation",
        "category": "Water and dams",
        "description": (
            "The government proposes constructing/expanding a dam on the Godavari river at Paithan "
            "to improve irrigation and electricity production while supplying municipal drinking water."
        ),
        "location": "Jayakwadi Dam, Paithan, Maharashtra",
        "latitude": 19.4856,
        "longitude": 75.3706,
        "scale_area_ha": 3500.0,
        "start_year": 2026,
        "completion_year": 2031,
        "benefits": "Irrigation water security for Marathwada, clean hydropower, municipal supply.",
        "concerns": "Downstream river flow reduction in dry seasons, reservoir evaporation, resettlement.",
        "annual_inflow_mcm": 2170.0,
        "proposed_storage_mcm": 1020.0,
        "baseline_downstream_mcm": 1450.0,
        "environmental_release_pct": 30,
        "affected_population": 4500,
    },
    "Highway Through Forest Corridor": {
        "project_name": "Western Ghats Four-Lane Highway Expansion",
        "category": "Transportation",
        "description": (
            "Widen a 45 km regional road passing near forested hills to reduce freight travel time "
            "and improve rural market connectivity."
        ),
        "location": "Nashik-Igatpuri Corridor, Maharashtra",
        "latitude": 19.6967,
        "longitude": 73.5625,
        "scale_area_ha": 280.0,
        "start_year": 2026,
        "completion_year": 2029,
        "benefits": "Faster logistics, lower vehicle idling, improved emergency access.",
        "concerns": "Tree clearing, wildlife habitat fragmentation, stormwater runoff.",
        "annual_vehicle_km": 3200000.0,
        "emission_factor_kg_per_vehicle_km": 0.21,
        "affected_population": 850,
    },
    "Solar Park & Green Microgrid": {
        "project_name": "Solapur Utility-Scale Solar & Agrivoltaics Park",
        "category": "Energy",
        "description": (
            "Develop a 150 MW solar energy facility on semi-arid land with dual-use shade crops "
            "to replace coal-fired grid electricity."
        ),
        "location": "Solapur District, Maharashtra",
        "latitude": 17.6599,
        "longitude": 75.9064,
        "scale_area_ha": 320.0,
        "start_year": 2026,
        "completion_year": 2028,
        "benefits": "Clean renewable electricity, lower carbon emissions, rural job creation.",
        "concerns": "Land conversion, panel-washing water demand in dry months.",
        "affected_population": 120,
    },
}

# Design tokens — Off-white + Deep Forest Green + Charcoal
COLORS = {
    "bg": "#F7F9F7",
    "surface": "#FFFFFF",
    "primary": "#1B4332",
    "secondary": "#2D6A4F",
    "accent": "#52796F",
    "muted_bg": "#E9F0EC",
    "text": "#1F2933",
    "muted_text": "#52606D",
    "border": "#D5E0D8",
    "green": "#15803D",
    "amber": "#B45309",
    "red": "#B91C1C",
    "grey": "#64748B",
}

DB_PATH = os.getenv("TM_DB_PATH", os.path.join("data", "time_machine.db"))
CHROMA_DIR = os.getenv("TM_CHROMA_DIR", os.path.join("data", "chroma_db"))
