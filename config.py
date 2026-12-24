import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = "TIME MACHINE"
APP_TAGLINE = "If we make this decision today, how will the surrounding environment and people's lives change in the future?"

PROJECT_CATEGORIES = [
    "Dam and Water Projects",
    "Deforestation and Forest Clearing",
    "Roads and Highways",
    "Buildings and Urban Construction",
    "Industrial Development",
    "Mining and Quarrying",
    "Solar and Wind Energy Projects",
    "Agricultural Expansion",
    "Riverfront Development",
    "Waste Management Projects",
]

SAMPLE_PROJECTS = {
    "Jayakwadi Dam Flow-Regulation Upgrade (Maharashtra)": {
        "project_name": "Jayakwadi Dam Upgrade & Flow-Regulation Plan",
        "category": "Dam and Water Projects",
        "location": "Jayakwadi Dam, Paithan, Maharashtra",
        "latitude": 19.4856,
        "longitude": 75.3706,
        "scale_area_ha": 3500.0,
        "start_year": 2026,
        "completion_year": 2030,
        "description": (
            "Proposed operational upgrade and flow-regulation plan at the existing Jayakwadi Dam on the "
            "Godavari River to improve irrigation reliability and municipal water supply while managing downstream releases."
        ),
        "benefits": "More reliable irrigation for Marathwada farms, municipal drinking water security, and clean hydropower.",
        "concerns": "Reduced dry-season downstream river flow, high summer evaporation, and aquatic habitat stress.",
        "annual_inflow_mcm": 2170.0,
        "proposed_storage_mcm": 1020.0,
        "baseline_downstream_mcm": 1450.0,
        "environmental_release_pct": 25,
        "affected_population": 4500,
    },
    "Clear 500 ha Forest for Industrial Zone": {
        "project_name": "Regional Forest Clearing & Industrial Estate",
        "category": "Deforestation and Forest Clearing",
        "location": "Vidarbha Forest Edge, Maharashtra",
        "latitude": 20.9320,
        "longitude": 77.7523,
        "scale_area_ha": 500.0,
        "start_year": 2026,
        "completion_year": 2029,
        "description": "Clear 500 hectares of forest land to establish a new industrial manufacturing zone.",
        "benefits": "Industrial land availability, new businesses, jobs, and road connectivity.",
        "concerns": "Loss of forest habitat, wildlife corridor fragmentation, soil erosion, and carbon loss.",
        "affected_population": 1200,
    },
    "Highway Through Forested Hills": {
        "project_name": "Four-Lane Forest Corridor Highway",
        "category": "Roads and Highways",
        "location": "Western Ghats Corridor, Maharashtra",
        "latitude": 19.6967,
        "longitude": 73.5625,
        "scale_area_ha": 280.0,
        "start_year": 2026,
        "completion_year": 2029,
        "description": "Construct a four-lane highway through a forested region to shorten inter-city travel times.",
        "benefits": "Faster travel, improved logistics efficiency, and regional business growth.",
        "concerns": "Forest fragmentation, disrupted wildlife crossings, noise, air pollution, and ribbon development.",
        "annual_vehicle_km": 3200000.0,
        "emission_factor_kg_per_vehicle_km": 0.21,
        "affected_population": 850,
    },
    "200 ha Residential Township": {
        "project_name": "Greenfield Residential Township",
        "category": "Buildings and Urban Construction",
        "location": "Peri-Urban Pune Belt, Maharashtra",
        "latitude": 18.5204,
        "longitude": 73.8567,
        "scale_area_ha": 200.0,
        "start_year": 2026,
        "completion_year": 2031,
        "description": "Construct a large residential township on 200 hectares of undeveloped open land.",
        "benefits": "New housing supply, local roads, public facilities, and construction/service jobs.",
        "concerns": "Loss of open land, higher stormwater runoff, rising groundwater demand, and urban heat.",
        "affected_population": 6000,
    },
    "Solar Energy Park (320 ha)": {
        "project_name": "Solapur Utility-Scale Solar Park",
        "category": "Solar and Wind Energy Projects",
        "location": "Solapur District, Maharashtra",
        "latitude": 17.6599,
        "longitude": 75.9064,
        "scale_area_ha": 320.0,
        "start_year": 2026,
        "completion_year": 2028,
        "description": "Develop a large solar park to generate clean electricity and replace fossil-fuel power.",
        "benefits": "Renewable electricity generation, lower greenhouse emissions, and clean energy jobs.",
        "concerns": "Land-use conversion, local habitat disturbance, and water needed for panel cleaning.",
        "affected_population": 150,
    },
}

# Off-white, Deep Forest Green, Muted Beige, Soft Green/Red/Grey palette
COLORS = {
    "bg": "#F8F9F6",
    "surface": "#FFFFFF",
    "beige": "#EFECE6",
    "primary": "#1B4332",
    "secondary": "#2D6A4F",
    "text": "#1F2933",
    "muted_text": "#52606D",
    "border": "#DCE2DC",
    "pos_bg": "#ECFDF5",
    "pos_border": "#86EFAC",
    "pos_text": "#166534",
    "neg_bg": "#FEF2F2",
    "neg_border": "#FCA5A5",
    "neg_text": "#991B1B",
    "unc_bg": "#F1F5F9",
    "unc_text": "#475569",
}

DB_PATH = os.getenv("TM_DB_PATH", os.path.join("data", "time_machine.db"))
CHROMA_DIR = os.getenv("TM_CHROMA_DIR", os.path.join("data", "chroma_db"))
