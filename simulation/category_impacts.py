from typing import Any

# Modular, plain-language impact templates & 6-domain indicator engine
# Every indicator has: label, calculation method, short explanation, confidence, and provenance.

CATEGORY_PROFILES: dict[str, dict[str, Any]] = {
    "Dam and Water Projects": {
        "positive": [
            "More water may become available for seasonal farm irrigation.",
            "Nearby farming communities may receive more reliable water supplies.",
            "Improved water storage could support municipal drinking water needs.",
            "Hydropower generation may contribute clean electricity to the grid.",
        ],
        "negative": [
            "Reduced downstream water flow may affect communities and farms further down the river.",
            "Higher reservoir evaporation in hot months can reduce the amount of usable water.",
            "Changes in natural river flow may disturb fish and aquatic habitats.",
            "Expanding reservoir edges or canals may affect nearby agricultural land or households.",
        ],
        "future_template": (
            "By {year}, {project_name} at {location} could improve irrigation and city water reliability. "
            "However, if downstream environmental releases are not carefully protected, river ecosystems and "
            "downstream towns may experience greater water stress during dry months."
        ),
        "weights": {"water": 3, "land": 2, "biodiversity": 2, "air": 0, "climate": 1, "human": 2},
    },
    "Deforestation and Forest Clearing": {
        "positive": [
            "More flat, cleared land becomes available for planned development or industry.",
            "New businesses and local employment opportunities may emerge.",
            "Local road access and utility infrastructure may expand.",
        ],
        "negative": [
            "Valuable forest habitat and mature tree cover will be lost.",
            "Wildlife movement corridors may become fragmented or blocked.",
            "Without tree roots, heavy monsoon rains can increase soil erosion and muddy runoff.",
            "Natural carbon storage in trees and soil decreases, adding to climate warming.",
            "Local communities who rely on forest produce and clean streams may be affected.",
        ],
        "future_template": (
            "By {year}, the {area:.0f} hectares cleared at {location} may be occupied by built infrastructure. "
            "Surrounding areas could face higher traffic, runoff, and heat, while wildlife may find it "
            "increasingly difficult to move between remaining forest patches."
        ),
        "weights": {"water": 2, "land": 3, "biodiversity": 3, "air": 2, "climate": 3, "human": 2},
    },
    "Roads and Highways": {
        "positive": [
            "Travel time between towns and markets may decrease significantly.",
            "Transport of farm produce and goods may become faster and more reliable.",
            "Nearby businesses and roadside services may benefit from better connectivity.",
        ],
        "negative": [
            "Forest or farmland along the route may become split into smaller fragments.",
            "Wildlife crossing routes may be disrupted without dedicated underpasses.",
            "Vehicle noise, dust, and exhaust emissions may increase near settlements.",
            "Unplanned construction and commercial sprawl often grow along new highways.",
        ],
        "future_template": (
            "By {year}, {project_name} may improve regional travel around {location}. However, new settlements "
            "and commercial activity could spread along the corridor, increasing landscape fragmentation "
            "unless land-use rules and wildlife crossings are enforced."
        ),
        "weights": {"water": 1, "land": 2, "biodiversity": 3, "air": 3, "climate": 2, "human": 2},
    },
    "Buildings and Urban Construction": {
        "positive": [
            "More housing and community facilities become available for growing families.",
            "New local roads, water lines, and public services may be built.",
            "Construction and local service-sector jobs may increase.",
        ],
        "negative": [
            "Open soil and green cover are replaced by concrete and paved surfaces.",
            "Monsoon rainwater cannot soak into the ground easily, increasing flood runoff.",
            "Local groundwater and municipal water demand will rise as people move in.",
            "Removal of trees can raise local summer temperatures (urban heat).",
        ],
        "future_template": (
            "By {year}, {location} could shift from relatively open land into a busy built-up neighbourhood. "
            "Water demand, daily traffic, and household waste may rise steadily as the population grows."
        ),
        "weights": {"water": 2, "land": 3, "biodiversity": 2, "air": 2, "climate": 2, "human": 2},
    },
    "Industrial Development": {
        "positive": [
            "New manufacturing jobs and regional economic activity may be created.",
            "Supply chains and local technical skills may strengthen.",
        ],
        "negative": [
            "Industrial water withdrawal may compete with local farming and drinking water.",
            "Air emissions, noise, and wastewater risks require strict treatment and monitoring.",
            "Heavy truck traffic may increase wear and congestion on nearby roads.",
        ],
        "future_template": (
            "By {year}, {project_name} could expand local employment at {location}, while increasing long-term "
            "pressure on local water supplies, air quality, and waste-treatment infrastructure."
        ),
        "weights": {"water": 3, "land": 2, "biodiversity": 2, "air": 3, "climate": 3, "human": 2},
    },
    "Mining and Quarrying": {
        "positive": [
            "Essential mineral or construction materials become available locally.",
            "Industrial supply chains and local employment may increase.",
        ],
        "negative": [
            "Topsoil stripping and deep excavation can severely degrade local land.",
            "Rock blasting and hauling increase dust and noise for nearby villages.",
            "Mine runoff and tailings can pollute nearby streams and groundwater.",
            "Natural habitats are disturbed and mine waste poses long-term restoration risks.",
        ],
        "future_template": (
            "By {year}, excavation across {area:.0f} hectares at {location} could alter landforms and water "
            "drainage, leaving long-term rehabilitation needs unless progressive restoration is enforced."
        ),
        "weights": {"water": 3, "land": 3, "biodiversity": 3, "air": 3, "climate": 2, "human": 3},
    },
    "Solar and Wind Energy Projects": {
        "positive": [
            "Clean renewable electricity generation increases.",
            "Dependence on polluting coal or fossil-fuel power decreases.",
            "Green energy infrastructure and maintenance jobs are created.",
        ],
        "negative": [
            "Large land areas may be converted from grazing, scrub, or open habitat.",
            "Site grading during construction can disturb topsoil and native plants.",
            "Solar panel cleaning may require water during dry months unless dry-cleaning is used.",
        ],
        "future_template": (
            "By {year}, {project_name} at {location} could supply significant clean electricity. Its overall "
            "environmental benefit depends on avoiding sensitive habitats and using low-water cleaning."
        ),
        "weights": {"water": 1, "land": 2, "biodiversity": 1, "air": 0, "climate": 0, "human": 1},
    },
    "Agricultural Expansion": {
        "positive": [
            "Local food and crop production capacity may increase.",
            "Rural farm incomes and agricultural employment may grow.",
        ],
        "negative": [
            "Clearing natural scrub or forest reduces wildlife habitat.",
            "Higher irrigation demand can strain local rivers and groundwater aquifers.",
            "Fertilizer and pesticide runoff may affect nearby stream water quality.",
        ],
        "future_template": (
            "By {year}, expanding cultivation across {area:.0f} hectares at {location} may boost crop output, "
            "but could increase groundwater stress unless water-efficient irrigation is adopted."
        ),
        "weights": {"water": 3, "land": 2, "biodiversity": 2, "air": 1, "climate": 1, "human": 1},
    },
    "Riverfront Development": {
        "positive": [
            "Public parks, walking paths, and recreational spaces may improve.",
            "Safe river access and local tourism may grow.",
        ],
        "negative": [
            "Concrete embankments can modify natural riverbanks and reduce floodplain absorption.",
            "Riverbank construction may disturb aquatic habitats and increase muddiness.",
            "Narrowing floodplains can worsen downstream flood peaks during heavy monsoons.",
        ],
        "future_template": (
            "By {year}, the riverfront at {location} could become a popular public space, though hard concrete "
            "banks may reduce natural flood buffering unless green, permeable floodplains are preserved."
        ),
        "weights": {"water": 2, "land": 2, "biodiversity": 2, "air": 1, "climate": 1, "human": 1},
    },
    "Waste Management Projects": {
        "positive": [
            "Organized waste collection and recycling reduce open dumping and litter.",
            "Proper composting or waste-to-energy can cut methane emissions and improve public hygiene.",
        ],
        "negative": [
            "Poorly lined landfills risk leaking leachate into groundwater and nearby streams.",
            "Odour, pests, and waste-truck traffic can affect nearby residential neighbourhoods.",
        ],
        "future_template": (
            "By {year}, {project_name} could significantly reduce unmanaged dumping around {location}, "
            "provided strict liner, leachate-treatment, and buffer-zone safeguards are maintained."
        ),
        "weights": {"water": 2, "land": 2, "biodiversity": 1, "air": 2, "climate": 1, "human": 2},
    },
}


def _score_to_label(score: int) -> str:
    if score <= 1:
        return "Low impact"
    if score == 2:
        return "Moderate impact"
    if score == 3:
        return "High impact"
    return "Critical impact"


def build_plain_language_impacts(params: dict[str, Any], sim_result: dict[str, Any]) -> dict[str, Any]:
    """
    Generate project-specific Positive/Negative explanations, 6 separate domain impact
    indicators, 8-dimension 'How Will This Place Change?' stages, and 4-future comparisons.
    """
    cat = str(params.get("category") or "Dam and Water Projects")
    profile = CATEGORY_PROFILES.get(cat, CATEGORY_PROFILES["Buildings and Urban Construction"])
    name = str(params.get("project_name") or "Proposed Project")
    loc = str(params.get("location") or "Selected Location")
    area = float(params.get("scale_area_ha", 300.0) or 300.0)
    pop = int(params.get("affected_population", 500) or 500)
    is_jayakwadi = "jayakwadi" in name.lower() or "jayakwadi" in loc.lower()

    positive = list(profile["positive"])
    negative = list(profile["negative"])

    if is_jayakwadi:
        positive.insert(0, "Upgrading flow regulation at the existing Jayakwadi Dam improves water reliability without building a brand-new dam.")
        negative.append("Unverified storage, evaporation, and downstream release assumptions must be confirmed with Maharashtra WRD records.")

    # Scale factor for impact severity (0 or +1 if large footprint)
    scale_boost = 1 if area >= 1000.0 else 0
    w = profile["weights"]
    provenance_tag = "Estimated (from screening model)" if sim_result else "Illustrative (category rules)"

    impact_scores = [
        {
            "domain": "Water impact",
            "level": _score_to_label(min(4, w["water"] + scale_boost)),
            "method": "Category water-sensitivity weight + project scale threshold (>= 1,000 ha) + water-balance output",
            "explanation": "Measures potential change to river flow, groundwater demand, or runoff.",
            "confidence": "Moderate (screening)",
            "provenance": provenance_tag,
        },
        {
            "domain": "Land impact",
            "level": _score_to_label(min(4, w["land"] + scale_boost)),
            "method": f"Footprint scale ({area:,.0f} ha) + land-conversion intensity for {cat}",
            "explanation": "Measures how much open soil, forest, or farmland is converted or disturbed.",
            "confidence": "Moderate (user area input)",
            "provenance": "Estimated (from user area)",
        },
        {
            "domain": "Biodiversity impact",
            "level": _score_to_label(min(4, w["biodiversity"] + scale_boost)),
            "method": "Habitat fragmentation & flow/clearing sensitivity weight",
            "explanation": "Indicates risk to local plants, wildlife movement, and river ecosystems.",
            "confidence": "Low–Moderate (no local species survey)",
            "provenance": "Illustrative",
        },
        {
            "domain": "Air impact",
            "level": _score_to_label(min(4, w["air"] + (1 if area >= 2000 else 0))),
            "method": "Transport/construction dust & emissions factor",
            "explanation": "Reflects dust during construction and ongoing traffic or industrial emissions.",
            "confidence": "Moderate",
            "provenance": provenance_tag,
        },
        {
            "domain": "Climate impact",
            "level": _score_to_label(min(4, w["climate"] + scale_boost)),
            "method": "Carbon sink loss vs. clean-energy/efficiency offset",
            "explanation": "Indicates whether the project adds greenhouse emissions or supports clean energy.",
            "confidence": "Moderate",
            "provenance": provenance_tag,
        },
        {
            "domain": "Human / community impact",
            "level": _score_to_label(min(4, w["human"] + (1 if pop >= 2000 else 0))),
            "method": f"Affected residents ({pop:,}) + livelihood/resource-access sensitivity",
            "explanation": "Balances jobs and services gained against displacement or resource competition.",
            "confidence": "Low–Moderate (requires local survey)",
            "provenance": "Estimated (from user population)",
        },
    ]

    # "HOW WILL THIS PLACE CHANGE?" across 8 dimensions in 3 stages
    surrounding_changes = {
        "TODAY": {
            "summary": f"At present, {loc} supports existing local land uses, nearby settlements (~{pop:,} residents in the study zone), and baseline water/vegetation conditions.",
            "dimensions": {
                "1. Land & vegetation": "Current mix of open land, agriculture, or natural vegetation.",
                "2. Water availability & quality": "Baseline seasonal river/groundwater availability before the proposed change.",
                "3. Air quality": "Existing local air quality without new project traffic or dust.",
                "4. Wildlife & biodiversity": "Existing habitats and movement corridors remain intact.",
                "5. Local climate & temperature": "Baseline regional temperature and shade cover.",
                "6. Nearby settlements": f"Existing towns and villages (~{pop:,} nearby residents).",
                "7. Human livelihoods": "Current farming, local trade, or forest-based livelihoods.",
                "8. Infrastructure & transport": "Current road, canal, and utility capacity.",
            },
        },
        "AFTER 10 YEARS": {
            "summary": f"Within 10 years, construction across ~{area:,.0f} ha could reshape land use, local water demand, and transport around {loc}.",
            "dimensions": {
                "1. Land & vegetation": f"Up to {area:,.0f} ha may be modified or built upon, reducing natural ground cover.",
                "2. Water availability & quality": "Water allocation and runoff patterns shift depending on project safeguards.",
                "3. Air quality": "Construction dust settles, while operational traffic or activity shapes local air.",
                "4. Wildlife & biodiversity": "Edge disturbance increases unless green buffers and crossings are included.",
                "5. Local climate & temperature": "Localized warming may appear where tree shade is replaced by pavement.",
                "6. Nearby settlements": "New workers, services, and housing pressure may grow near the site.",
                "7. Human livelihoods": "New project jobs emerge, while traditional resource users may need support.",
                "8. Infrastructure & transport": "New access roads, canals, or power lines increase regional connectivity.",
            },
        },
        "AFTER 25 YEARS": {
            "summary": profile["future_template"].format(year=2050, project_name=name, location=loc, area=area),
            "dimensions": {
                "1. Land & vegetation": "Long-term landscape reflects either sprawling conversion or compact green design.",
                "2. Water availability & quality": "Climate variability and demand growth test water security and river health.",
                "3. Air quality": "Cleaner transport/controls keep air healthy; unmanaged growth worsens haze.",
                "4. Wildlife & biodiversity": "Connected corridors preserve species; fragmented patches lose diversity.",
                "5. Local climate & temperature": "Green cover and water bodies help cool summers; bare concrete raises heat.",
                "6. Nearby settlements": "Surrounding towns adapt to long-term resource and housing demand.",
                "7. Human livelihoods": "Sustainable water/land management protects long-term farming and local jobs.",
                "8. Infrastructure & transport": "Facilities require maintenance and climate-resilient upgrades.",
            },
        },
    }

    # 4-Future Comparison Table
    future_comparisons = [
        {
            "Future": "Original Plan",
            "What happens": "Development continues with the initial proposed design.",
            "Positive outcomes": "; ".join(positive[:2]),
            "Negative outcomes": "; ".join(negative[:2]),
            "Changes to surroundings": f"Full ~{area:,.0f} ha footprint developed with standard safeguards.",
            "Risks": "Higher long-term resource stress, habitat loss, or community disruption.",
            "Who benefits": "Primary project beneficiaries, contractors, and direct service users.",
            "Who may be affected": "Downstream/nearby communities, wildlife habitats, and traditional land users.",
        },
        {
            "Future": "Modified Plan",
            "What happens": "Project proceeds with built-in environmental safeguards (buffers, eco-flows, crossings).",
            "Positive outcomes": "Delivers core project benefits while cutting avoidable environmental damage.",
            "Negative outcomes": "Moderate land and resource disturbance still remains.",
            "Changes to surroundings": f"Smaller effective disturbance (~{area*0.7:,.0f} ha) with protective buffers.",
            "Risks": "Requires strict monitoring and enforcement to maintain safeguards.",
            "Who benefits": "Both project users and nearby communities retain better resource access.",
            "Who may be affected": "Minor trade-offs in project cost or peak capacity.",
        },
        {
            "Future": "Sustainable Plan",
            "What happens": "Lower-impact alternative is chosen (efficiency, restoration, compact or clean design).",
            "Positive outcomes": "Best long-term balance of clean resources, resilience, and community well-being.",
            "Negative outcomes": "Lowest environmental footprint; may require phased rollout.",
            "Changes to surroundings": "Preserves green corridors, water quality, and cooler local microclimate.",
            "Risks": "Needs upfront coordination, policy support, and community participation.",
            "Who benefits": "Future generations, local ecosystems, farmers, and urban residents.",
            "Who may be affected": "Conventional high-footprint development interests.",
        },
        {
            "Future": "No Project",
            "What happens": "Existing land use and river/forest conditions are largely maintained.",
            "Positive outcomes": "Zero new construction disturbance, zero displacement, existing habitats intact.",
            "Negative outcomes": "Proposed benefits (new water storage, roads, housing, or clean power) are foregone.",
            "Changes to surroundings": "Gradual background population and climate pressures continue.",
            "Risks": "Unaddressed baseline challenges (e.g., drought vulnerability or traffic congestion).",
            "Who benefits": "Existing ecosystems and communities wanting no land-use change.",
            "Who may be affected": "Groups waiting for improved water, housing, or transport services.",
        },
    ]

    return {
        "positive_impacts": positive,
        "negative_impacts": negative,
        "future_explanation": profile["future_template"].format(year=2040, project_name=name, location=loc, area=area),
        "impact_scores": impact_scores,
        "surrounding_changes": surrounding_changes,
        "future_comparisons": future_comparisons,
    }
