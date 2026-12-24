import io
import textwrap
from typing import Any
import pandas as pd


def generate_csv_report(state: dict[str, Any]) -> bytes:
    """Export scenario comparison table with project metadata as UTF-8 CSV."""
    scenarios = state.get("scenarios", [])
    if not scenarios:
        df = pd.DataFrame([{"note": "No scenarios available."}])
    else:
        df = pd.DataFrame(scenarios)
        df.insert(0, "project_name", state.get("project_name", ""))
        df.insert(1, "category", state.get("category", ""))
        df.insert(2, "location", state.get("location", ""))
    return df.to_csv(index=False).encode("utf-8")


def _escape_pdf_text(text: str) -> str:
    ascii_text = text.encode("latin-1", errors="replace").decode("latin-1")
    return ascii_text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _build_pdf_bytes(lines: list[str]) -> bytes:
    """Pure-Python multi-page PDF 1.4 generator."""
    lines_per_page = 48
    chunks = [lines[i : i + lines_per_page] for i in range(0, max(1, len(lines)), lines_per_page)]
    objects: list[bytes] = []
    page_ids = [4 + idx * 2 for idx in range(len(chunks))]
    kids = " ".join(f"{pid} 0 R" for pid in page_ids)

    objects.append(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")
    objects.append(f"2 0 obj\n<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>\nendobj\n".encode("latin-1"))
    objects.append(b"3 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n")

    for idx, chunk in enumerate(chunks):
        pid = 4 + idx * 2
        cid = pid + 1
        cmds = ["BT", "/F1 10 Tf", "50 750 Td", "14 TL"]
        for line in chunk:
            cmds.append(f"({_escape_pdf_text(line)}) Tj T*")
        cmds.append("ET")
        stream = "\n".join(cmds).encode("latin-1")

        objects.append(
            f"{pid} 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            f"/Resources << /Font << /F1 3 0 R >> >> /Contents {cid} 0 R >>\nendobj\n".encode("latin-1")
        )
        objects.append(
            f"{cid} 0 obj\n<< /Length {len(stream)} >>\nstream\n".encode("latin-1") + stream + b"\nendstream\nendobj\n"
        )

    buf = io.BytesIO()
    buf.write(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(buf.tell())
        buf.write(obj)
    xref = buf.tell()
    buf.write(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("latin-1"))
    for off in offsets[1:]:
        buf.write(f"{off:010d} 00000 n \n".encode("latin-1"))
    buf.write(f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode("latin-1"))
    return buf.getvalue()


def generate_pdf_report(state: dict[str, Any]) -> bytes:
    """Generate a complete PDF decision report covering all required sections."""
    lines: list[str] = []

    def heading(title: str):
        lines.append("")
        lines.append(f"=== {title.upper()} ===")

    def wrap(text: str, prefix: str = ""):
        for para in str(text).splitlines():
            clean = para.strip()
            if clean:
                lines.extend(textwrap.wrap(f"{prefix}{clean}", width=92))

    inp = state.get("inputs", {})
    lines.append("TIME MACHINE - ENVIRONMENTAL DECISION INTELLIGENCE REPORT")
    lines.append(f"Mode: {state.get('mode', 'Offline Deterministic Engine')}")
    lines.append("-" * 88)

    heading("1. Project Details")
    wrap(f"Project: {state.get('project_name', inp.get('project_name', ''))}")
    wrap(f"Category: {state.get('category', inp.get('category', ''))}")
    wrap(f"Location: {state.get('location', inp.get('location', ''))}")
    wrap(f"Timeline: {inp.get('start_year', 2026)} to {inp.get('completion_year', 2031)}")
    wrap(f"Description: {inp.get('description', '')}")

    heading("2. Executive Summary & Baseline")
    wrap(state.get("executive_summary", ""))
    wrap(state.get("research_output", {}).get("summary", ""))

    plain = state.get("plain_impacts", {})
    if plain:
        heading("3. Positive & Negative Impacts")
        for p in plain.get("positive_impacts", []):
            wrap(p, prefix="+ ")
        for n in plain.get("negative_impacts", []):
            wrap(n, prefix="- ")
        heading("4. Future Environmental Changes")
        wrap(plain.get("future_explanation", ""))

    heading("5. Simulation Results & Scenario Comparison")
    for sc in state.get("scenarios", []):
        wrap(" | ".join(f"{k}: {v}" for k, v in sc.items()), prefix="- ")

    heading("4. Alternative Solutions & Recommendations")
    for alt in state.get("alternatives", []):
        wrap(f"{alt.get('option', '')}: {alt.get('environmental_impact', '')} (Risks: {alt.get('remaining_risks', '')})", prefix="* ")
    for m in state.get("mitigations", []):
        wrap(m, prefix="- ")

    heading("5. Data Sources, Uncertainty & Limitations")
    for ds in state.get("datasets", []):
        wrap(
            f"{ds.get('dataset_name', '')} | {ds.get('source_org', '')} | "
            f"Period: {ds.get('period', '')} | Retrieved: {ds.get('retrieval_date', '')}",
            prefix="* ",
        )
    ver = state.get("verification_output", {})
    for u in ver.get("uncertainty_notes", []):
        wrap(u, prefix="! ")
    for miss in ver.get("missing_information", []):
        wrap(miss, prefix="? ")

    return _build_pdf_bytes(lines)
