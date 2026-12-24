from datetime import datetime, timezone
from typing import Any
import requests

from backend.data_sources.cache_utils import get_cached, set_cached
from backend.data_sources.imd import fetch_imd_weather_status
from backend.data_sources.india_wris import fetch_india_wris_and_nwdp
from backend.data_sources.maharashtra_water import fetch_maharashtra_water_status


def fetch_nasa_power_climatology(lat: float, lon: float) -> dict[str, Any]:
    """
    Retrieve real historical climatology (precipitation & 2m temperature) from NASA POWER API.
    Caches results and records full dataset metadata. Never fabricates data on failure.
    """
    cache_key = f"nasa_power_{round(lat, 2)}_{round(lon, 2)}"
    cached = get_cached(cache_key, ttl_seconds=86400)
    if cached is not None:
        return {**cached, "cached": True}

    url = (
        "https://power.larc.nasa.gov/api/temporal/climatology/point"
        f"?parameters=PRECTOTCORR,T2M&community=AG&longitude={lon:.4f}&latitude={lat:.4f}&format=JSON"
    )
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    try:
        r = requests.get(url, timeout=8, headers={"User-Agent": "TimeMachineEnvIntel/1.0"})
        r.raise_for_status()
        data = r.json()
        params = (data.get("properties") or {}).get("parameter") or {}
        precip = params.get("PRECTOTCORR", {})
        temp = params.get("T2M", {})
        ann_precip_mm_day = precip.get("ANN")
        ann_temp_c = temp.get("ANN")
        ann_precip_mm_yr = round(float(ann_precip_mm_day) * 365.25, 1) if ann_precip_mm_day is not None else None

        result = {
            "available": True,
            "dataset_name": "NASA POWER Agroclimatology Climatology",
            "source_org": "NASA Langley Research Center (POWER)",
            "source_url": url,
            "geographic_coverage": f"Point ({lat:.3f}, {lon:.3f})",
            "period": "1981–2020 Climatology",
            "units": "mm/year (precip), °C (temp)",
            "retrieval_date": ts,
            "limitations": "Gridded 0.5°×0.625° satellite/reanalysis climatology; not a local rain-gauge station.",
            "annual_precipitation_mm": ann_precip_mm_yr,
            "mean_temperature_c": round(float(ann_temp_c), 2) if ann_temp_c is not None else None,
            "monthly_precip_mm_day": {k: v for k, v in precip.items() if k != "ANN"},
            "cached": False,
        }
        set_cached(cache_key, result)
        return result
    except Exception as exc:
        return {
            "available": False,
            "dataset_name": "NASA POWER Agroclimatology Climatology",
            "source_org": "NASA Langley Research Center (POWER)",
            "source_url": url,
            "geographic_coverage": f"Point ({lat:.3f}, {lon:.3f})",
            "period": "Unavailable",
            "units": "mm/year, °C",
            "retrieval_date": ts,
            "limitations": f"Could not retrieve NASA POWER data ({type(exc).__name__}).",
            "annual_precipitation_mm": None,
            "mean_temperature_c": None,
            "cached": False,
        }


def fetch_world_bank_forest_context(country_code: str = "IND") -> dict[str, Any]:
    """
    Retrieve real national forest-area % indicator from World Bank Open Data API.
    """
    cache_key = f"wb_forest_{country_code}"
    cached = get_cached(cache_key, ttl_seconds=86400)
    if cached is not None:
        return {**cached, "cached": True}

    url = f"https://api.worldbank.org/v2/country/{country_code}/indicator/AG.LND.FRST.ZS?format=json&per_page=8"
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    try:
        r = requests.get(url, timeout=8, headers={"User-Agent": "TimeMachineEnvIntel/1.0"})
        r.raise_for_status()
        payload = r.json()
        records = payload[1] if isinstance(payload, list) and len(payload) > 1 else []
        valid = [{"year": rec["date"], "forest_pct": round(float(rec["value"]), 2)} for rec in records if rec.get("value") is not None]
        latest = valid[0] if valid else None
        result = {
            "available": bool(valid),
            "dataset_name": "Forest area (% of land area) — AG.LND.FRST.ZS",
            "source_org": "World Bank Open Data / FAO",
            "source_url": url,
            "geographic_coverage": f"Country: {country_code}",
            "period": f"{valid[-1]['year']}–{valid[0]['year']}" if valid else "N/A",
            "units": "% of land area",
            "retrieval_date": ts,
            "limitations": "National-level FAO/World Bank aggregate; does not capture local district canopy loss.",
            "latest": latest,
            "series": valid,
            "cached": False,
        }
        set_cached(cache_key, result)
        return result
    except Exception as exc:
        return {
            "available": False,
            "dataset_name": "Forest area (% of land area) — AG.LND.FRST.ZS",
            "source_org": "World Bank Open Data / FAO",
            "source_url": url,
            "geographic_coverage": f"Country: {country_code}",
            "period": "Unavailable",
            "units": "% of land area",
            "retrieval_date": ts,
            "limitations": f"Could not retrieve World Bank data ({type(exc).__name__}).",
            "latest": None,
            "series": [],
            "cached": False,
        }


def gather_all_traceable_sources(lat: float, lon: float, location: str, district: str = "Maharashtra", basin: str = "Godavari Basin") -> list[dict[str, Any]]:
    """Collect metadata and live status from NASA POWER, World Bank, and India/Maharashtra portals."""
    nasa = fetch_nasa_power_climatology(lat, lon)
    wb = fetch_world_bank_forest_context("IND")
    wris = fetch_india_wris_and_nwdp(basin, location)
    imd = fetch_imd_weather_status(district)
    mh = fetch_maharashtra_water_status(district, basin)

    datasets = [nasa, wb]
    datasets.append(
        {
            "available": wris["status"] != "UNAVAILABLE",
            "dataset_name": "India-WRIS & NWDP Hydrological Portals",
            "source_org": "Central Water Commission / NWIC",
            "source_url": "https://indiawris.gov.in/wris/",
            "geographic_coverage": basin,
            "period": "Portal Check",
            "units": "MCM / m (portal download)",
            "retrieval_date": wris["timestamp"],
            "limitations": f"Portal status: {wris['status']}. Upload exported CSV for site-level river series.",
        }
    )
    datasets.append(
        {
            "available": imd["status"] == "LIVE_API",
            "dataset_name": "IMD District Weather & Rainfall",
            "source_org": "India Meteorological Department",
            "source_url": imd["source_url"],
            "geographic_coverage": district,
            "period": "Portal Check",
            "units": "mm, °C",
            "retrieval_date": imd["timestamp"],
            "limitations": imd["note"],
        }
    )
    datasets.append(
        {
            "available": mh["status"] == "REACHABLE_PORTAL",
            "dataset_name": "Maharashtra GSDA & WRD Pravah",
            "source_org": "Govt. of Maharashtra (GSDA / WRD)",
            "source_url": "https://wrd.maharashtra.gov.in/",
            "geographic_coverage": f"{district}, Maharashtra",
            "period": "Portal Check",
            "units": "MCM / m bgl",
            "retrieval_date": mh["timestamp"],
            "limitations": "Portal reports require manual CSV/PDF upload for automated numeric ingestion.",
        }
    )
    return datasets
