# 🌍 TIME MACHINE
### An Agentic AI-Powered Decision Simulation Platform

**See the possible consequences of today's decisions before they become tomorrow's reality.**

## 📌 Overview

TIME MACHINE is an **Agentic AI-powered decision simulation platform** designed to help people understand how decisions made today can affect the future.

It allows users to explore a scenario, analyse its potential consequences, identify risks, and discover alternative solutions. By combining AI agents, real-world data, and scientific simulation techniques, the platform aims to turn complex decisions into understandable, visual insights.

Imagine a government planning to construct a dam. Before implementing the project, TIME MACHINE can help analyse potential changes in river flow, effects on downstream communities, environmental impacts, ecosystem disruption, and possible long-term consequences. It can also explore mitigation strategies and alternative approaches.

The goal is simple: **Don't just make decisions. Understand their possible impact on the future.**

## 🎯 Problem Statement

Many important decisions involving infrastructure, transportation, environmental planning, and sustainability have long-term consequences.

However:
- Their effects can be difficult to predict.
- Environmental and social risks may be overlooked.
- Decision-makers may lack a clear comparison of alternative solutions.
- The long-term consequences of present-day actions are not always easy to visualise.

TIME MACHINE aims to address these challenges through AI-assisted analysis and scenario-based simulations.

## 💡 Our Solution

TIME MACHINE provides a platform where users can:

1. **Create a Scenario:** Enter a proposed project, policy, or decision.
2. **Analyse the Present:** Understand the existing conditions using available data and research.
3. **Explore the Past:** Examine relevant historical information and trends where data is available.
4. **Simulate Possible Futures:** Explore potential outcomes under different assumptions and scenarios.
5. **Identify Risks:** Discover possible environmental, social, and infrastructure-related challenges.
6. **Find Better Solutions:** Receive alternative approaches and mitigation recommendations.
7. **Visualise the Impact:** Understand results through interactive charts, maps, and visual reports.

## ⚙️ Key Features

- **AI-Powered Scenario Analysis:** Uses specialised AI agents to understand user-provided decisions and break them into analysable components.
- **Past, Present and Future Exploration:** Connects historical context, current conditions, and possible future scenarios.
- **Environmental Impact Analysis:** Explores potential effects on water resources, ecosystems, land use, and sustainability.
- **Risk Identification:** Highlights possible negative consequences and areas that require attention.
- **Alternative Solution Generation:** Suggests mitigation measures and more sustainable alternatives.
- **Interactive Visualisation:** Presents simulation results using charts, maps, and other visual elements.
- **Evidence-Based Insights:** Aims to connect AI-generated explanations with available datasets, research, assumptions, and scientific models.

## 🏗️ Example Use Case: Dam Construction

Suppose a government proposes building a dam on a river.

TIME MACHINE can organise the analysis into the following stages:

| Stage | What the platform explores |
|---|---|
| Existing conditions | Current river flow, surrounding land, ecosystems, and communities |
| Proposed decision | Location, scale, and purpose of the proposed dam |
| Environmental impact | Potential effects on water flow, aquatic habitats, and biodiversity |
| Downstream impact | Possible effects on agriculture, settlements, and water availability |
| Future scenarios | Potential outcomes under different environmental and operational assumptions |
| Mitigation | Possible measures to reduce environmental and social risks |
| Alternatives | Other approaches that may achieve similar objectives |

The results help users understand trade-offs and compare possible approaches before making a decision.

*Note: Actual numerical predictions require appropriate datasets and validated scientific simulation models. AI-generated explanations alone are not treated as scientific proof.*

## 🧠 How It Works

TIME MACHINE follows an agent-based workflow:

1. **User Input:** The user describes a decision or proposed project.
2. **Research Agent:** Collects relevant background information and available data.
3. **Analysis Agent:** Breaks down the scenario into important factors and identifies potential impacts.
4. **Verification Agent:** Checks sources, assumptions, and the consistency of available evidence.
5. **Simulation Layer:** Uses appropriate calculations, datasets, and domain-specific models to explore possible outcomes.
6. **Recommendation Agent:** Identifies risks and suggests alternatives or mitigation strategies.
7. **Visualisation Layer:** Presents the findings in an understandable format.

AI agents coordinate the workflow and explain the results, while scientific calculations are handled by appropriate computational methods and validated models.

## 🛠️ Technology Stack

The project is designed around Python and AI-agent orchestration.

| Technology | Purpose |
|---|---|
| Python | Core development language |
| Streamlit | Interactive user interface |
| LangChain | AI application and agent integration |
| LangGraph | Agent workflow orchestration |
| Gemini API | Language model intelligence |
| ChromaDB | Vector storage for retrieved knowledge |
| NumPy & Pandas | Data processing and numerical analysis |
| SciPy | Scientific and mathematical computations |
| Plotly | Interactive charts and visualisations |
| Folium | Geographic map visualisation |
| Pydantic | Structured data validation |

Additional scientific simulation tools and geospatial libraries can be integrated as the project evolves.

## 🗂️ Project Structure

```text
TIME_MACHINE/
│
├── app.py                  # Streamlit application
├── config.py               # Categories, sample projects, and theme settings
├── requirements.txt        # Python dependencies
├── render.yaml             # Render deployment Blueprint
├── .env.example            # Example environment variables
│
├── agents/
│   ├── schemas.py
│   ├── research_agent.py
│   ├── impact_agent.py
│   ├── scenario_agent.py
│   ├── solution_agent.py
│   └── verification_agent.py
│
├── workflow/
│   └── graph.py            # 5-agent LangGraph orchestration
│
├── simulation/
│   ├── category_impacts.py # 10-category plain-language impact & 6-indicator engine
│   ├── water_model.py
│   ├── land_use_model.py
│   ├── transport_model.py
│   └── environmental_model.py
│
├── data/
│   ├── loaders.py          # PDF, CSV, JSON, webpage ingestion
│   ├── retrieval.py        # ChromaDB evidence store
│   └── sources.py          # NASA POWER, World Bank & regional connectors
│
├── database/
│   └── db.py               # SQLite project & run history
│
├── visualizations/
│   ├── charts.py
│   └── maps.py
│
├── reports/
│   └── generate_report.py  # PDF & CSV report exports
│
└── README.md
```

*The structure reflects the current modular organisation; additional modules can be added as development progresses.*

## 🚀 Getting Started

### Prerequisites

- Python 3.11 or later
- A Gemini API key *(optional — the app also works offline in deterministic mode)*
- Git

### 1. Clone the repository

```bash
git clone https://github.com/krish-21rr/Time_Machine_v3.git
cd Time_Machine_v3
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_gemini_api_key
```

Never upload your API keys or `.env` file to GitHub.

### 5. Run the application

```bash
python -m streamlit run app.py
```

Open the local URL displayed in your terminal to access the application.

## 🌱 Future Scope

TIME MACHINE is envisioned as an extensible decision-support platform.

Future developments may include:

- 3D visualisation of environmental and infrastructure scenarios.
- More advanced river-flow and flood simulations.
- Climate-change impact modelling.
- Smart-city and transportation planning.
- Historical environmental data comparisons.
- Multiple future scenarios with adjustable assumptions.
- Integration with government, satellite, and scientific datasets.
- Detailed simulation reports for policymakers and researchers.

## ⚠️ Important Note

TIME MACHINE is intended as an exploratory decision-support and simulation platform, not a replacement for professional engineering, environmental assessments, or government decision-making.

The reliability of its outputs depends on the quality of the underlying data, scientific models, and assumptions. Simulated futures represent possible scenarios, not guaranteed predictions.

## 🌍 Our Vision

We believe that better decisions begin with understanding their consequences.

TIME MACHINE aims to bring artificial intelligence, scientific simulation, and interactive visualisation together to help people explore possibilities, understand risks, and make more informed and sustainable decisions.

**Explore the past. Understand the present. Simulate the future.**

---

*Built with curiosity, AI, and a vision for a more sustainable future.* 🚀
