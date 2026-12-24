# TIME MACHINE — AI-Powered Environmental Decision Intelligence

TIME MACHINE helps users understand how present-day decisions (dams, highways, urban expansion, energy, forestry) affect the environment, society, and future scenarios across **Past**, **Present**, and **Future (2030–2060)**.

## Architecture
- **UI (`app.py`, `components/ui.py`)**: Light off-white & deep forest green Streamlit interface with 6 sections (*Overview*, *New Decision*, *Environmental Analysis*, *Future Scenarios*, *Alternative Solutions*, *Reports and History*).
- **5-Agent LangGraph Workflow (`workflow/graph.py`, `agents/`)**: Pydantic-validated *Research*, *Environmental Impact*, *Future Scenario*, *Solution*, and *Verification* agents.
- **Scientific Simulation Engine (`simulation/`)**: Modular water-balance, land-use, transport, and environmental/forestry screening models.
- **Real Data & RAG (`data/`)**: Live NASA POWER climatology and World Bank Open Data connectors, India/Maharashtra water & weather portal checks, plus PDF/CSV/JSON/Webpage ingestion into ChromaDB.
- **Storage & Reports (`database/db.py`, `reports/generate_report.py`)**: SQLite persistence and downloadable PDF & CSV reports.

## Setup & Run (Windows)
```cmd
.venv\Scripts\activate
python -m pip install -r requirements.txt
copy .env.example .env
python -m streamlit run app.py
```

Add `GOOGLE_API_KEY` to `.env` to enable Gemini AI explanations. The platform also runs completely offline in **Offline Deterministic Engine** mode without API keys.

## Streamlit Community Cloud Deployment
1. Push the repository to GitHub (excluding `.env`, `data/time_machine.db`, `data/chroma_db/`, and `data/cache/`).
2. In Streamlit Community Cloud, set the main file path to `app.py`.
3. Optionally add `GOOGLE_API_KEY` in **App Settings → Secrets**.
