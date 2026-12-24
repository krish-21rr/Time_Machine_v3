# TIME MACHINE 2.0 — Simple, Visual, Impact-Based Decision Simulator

TIME MACHINE helps ordinary people understand:
> *"If we make this decision today, how will the surrounding environment and people's lives change in the future?"*

## Features
- **5 Simple Sections**: **A. EXPLORE**, **B. MAKE A DECISION**, **C. IMPACT ANALYSIS**, **D. EXPLORE THE FUTURE**, **E. REPORT**.
- **10 Project Categories**: Dam & Water Projects (including Jayakwadi Dam Flow-Regulation Upgrade), Deforestation, Roads & Highways, Urban Construction, Industrial Development, Mining, Solar & Wind Energy, Agricultural Expansion, Riverfront Development, and Waste Management.
- **Words Before Numbers**: Clear Positive Impacts, Negative Impacts, *"How Will This Place Change?"* (Today, After 10 Years, After 25 Years across 8 surrounding dimensions), and 6 separate domain impact indicators with explicit calculation methods and confidence labels.
- **5-Agent LangGraph Workflow**: Research, Environmental Impact, Future Scenario, Alternative/Solution, and Verification agents — works offline without API keys using deterministic screening models, or with Gemini when `GOOGLE_API_KEY` is set.
- **Real Data & Evidence**: NASA POWER climatology, World Bank Open Data, Folium maps, SQLite run history, ChromaDB document indexing (PDF/CSV/JSON), and downloadable PDF/CSV reports.

## Setup & Run (Windows 11)
```cmd
.venv\Scripts\activate
python -m pip install -r requirements.txt
copy .env.example .env
python -m streamlit run app.py
```

Run automated tests:
```cmd
.venv\Scripts\python.exe tests\test_time_machine.py
```
