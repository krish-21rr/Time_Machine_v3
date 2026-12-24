import json
import os
import sqlite3
from datetime import datetime, timezone
from typing import Any

from config import DB_PATH


class DatabaseManager:
    """
    Lightweight SQLite persistence layer for projects, simulation runs, scenarios,
    retrieved sources, recommendations, and report metadata.
    Designed with clean methods so PostgreSQL can be swapped in later.
    """

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path) or ".", exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS projects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    location TEXT NOT NULL,
                    latitude REAL,
                    longitude REAL,
                    description TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS simulation_runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_id INTEGER NOT NULL,
                    inputs_json TEXT NOT NULL,
                    summary TEXT,
                    mode TEXT,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (project_id) REFERENCES projects(id)
                );

                CREATE TABLE IF NOT EXISTS scenario_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id INTEGER NOT NULL,
                    scenario_name TEXT NOT NULL,
                    data_json TEXT NOT NULL,
                    FOREIGN KEY (run_id) REFERENCES simulation_runs(id)
                );

                CREATE TABLE IF NOT EXISTS retrieved_sources (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id INTEGER NOT NULL,
                    dataset_name TEXT NOT NULL,
                    source_org TEXT NOT NULL,
                    source_url TEXT,
                    period TEXT,
                    units TEXT,
                    retrieved_at TEXT,
                    limitations TEXT,
                    FOREIGN KEY (run_id) REFERENCES simulation_runs(id)
                );

                CREATE TABLE IF NOT EXISTS recommendations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id INTEGER NOT NULL,
                    recommendation_text TEXT NOT NULL,
                    FOREIGN KEY (run_id) REFERENCES simulation_runs(id)
                );

                CREATE TABLE IF NOT EXISTS reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id INTEGER NOT NULL,
                    format TEXT NOT NULL,
                    filename TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (run_id) REFERENCES simulation_runs(id)
                );
                """
            )

    def save_analysis(self, state: dict[str, Any]) -> int:
        """Persist a completed 5-agent analysis run and return run_id."""
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        inp = state.get("inputs", {})
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO projects (project_name, category, location, latitude, longitude, description, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    str(state.get("project_name", inp.get("project_name", "Untitled"))),
                    str(state.get("category", inp.get("category", "Other"))),
                    str(state.get("location", inp.get("location", "Unspecified"))),
                    float(inp.get("latitude", 19.4856) or 19.4856),
                    float(inp.get("longitude", 75.3706) or 75.3706),
                    str(inp.get("description", "")),
                    now,
                ),
            )
            project_id = int(cur.lastrowid)

            # Avoid storing huge uploaded_data blobs inside inputs_json
            compact_inputs = {k: v for k, v in inp.items() if k not in ("uploaded_data", "forest_historical_data")}
            cur_run = conn.execute(
                """
                INSERT INTO simulation_runs (project_id, inputs_json, summary, mode, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    project_id,
                    json.dumps(compact_inputs),
                    str(state.get("executive_summary", ""))[:1500],
                    str(state.get("mode", "Offline / Deterministic")),
                    now,
                ),
            )
            run_id = int(cur_run.lastrowid)

            for sc in state.get("scenarios", []):
                conn.execute(
                    "INSERT INTO scenario_results (run_id, scenario_name, data_json) VALUES (?, ?, ?)",
                    (run_id, str(sc.get("scenario", "Scenario")), json.dumps(sc)),
                )

            for src in state.get("datasets", []):
                conn.execute(
                    """
                    INSERT INTO retrieved_sources
                    (run_id, dataset_name, source_org, source_url, period, units, retrieved_at, limitations)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        run_id,
                        str(src.get("dataset_name", "")),
                        str(src.get("source_org", "")),
                        str(src.get("source_url", "")),
                        str(src.get("period", "")),
                        str(src.get("units", "")),
                        str(src.get("retrieval_date", "")),
                        str(src.get("limitations", "")),
                    ),
                )

            for rec in state.get("mitigations", []):
                conn.execute(
                    "INSERT INTO recommendations (run_id, recommendation_text) VALUES (?, ?)",
                    (run_id, str(rec)),
                )

        return run_id

    def record_report_export(self, run_id: int, fmt: str, filename: str) -> None:
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO reports (run_id, format, filename, created_at) VALUES (?, ?, ?, ?)",
                (run_id, fmt, filename, now),
            )

    def list_recent_runs(self, limit: int = 20) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT r.id AS run_id, p.project_name, p.category, p.location, r.mode, r.created_at, r.summary
                FROM simulation_runs r
                JOIN projects p ON p.id = r.project_id
                ORDER BY r.id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
            return [dict(r) for r in rows]
