from typing import Any
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

LIGHT_LAYOUT = dict(
    template="plotly_white",
    paper_bgcolor="rgba(255, 255, 255, 0.0)",
    plot_bgcolor="#FFFFFF",
    font=dict(color="#1F2933", family="Inter, system-ui, sans-serif"),
    xaxis=dict(gridcolor="#E5EAE6", zerolinecolor="#CBD5E1"),
    yaxis=dict(gridcolor="#E5EAE6", zerolinecolor="#CBD5E1"),
)

FOREST_PALETTE = ["#64748B", "#B91C1C", "#D97706", "#1B4332", "#2D6A4F"]


def build_scenario_bar_chart(scenarios: list[dict[str, Any]], metric: str, title: str | None = None) -> go.Figure:
    """Clean light-themed bar chart comparing scenarios on a selected numeric metric."""
    df = pd.DataFrame(scenarios)
    fig = px.bar(
        df,
        x="scenario",
        y=metric,
        color="scenario",
        color_discrete_sequence=FOREST_PALETTE,
        title=title or f"Scenario Comparison: {metric.replace('_', ' ').title()}",
        text_auto=".2s",
    )
    fig.update_layout(**LIGHT_LAYOUT, showlegend=False, height=370, margin=dict(l=20, r=20, t=50, b=20))
    fig.update_traces(marker_line_width=0, textposition="outside")
    return fig


def build_timeline_comparison_chart(timeline_series: list[dict[str, Any]]) -> go.Figure:
    """
    Plot Past (1990–2020), Present (2025), and Modelled Future (2030, 2040, 2050, 2060)
    across Do Nothing, Original Proposal, Modified Proposal, and Sustainable Alternative.
    """
    df = pd.DataFrame(timeline_series)
    fig = go.Figure()

    colors = {
        "Do Nothing": "#64748B",
        "Original Proposal": "#B91C1C",
        "Modified Proposal": "#D97706",
        "Sustainable Alternative": "#1B4332",
    }
    for col, color in colors.items():
        if col in df.columns:
            fig.add_trace(
                go.Scatter(
                    x=df["year"],
                    y=df[col],
                    mode="lines+markers",
                    name=col,
                    line=dict(color=color, width=3, dash="solid" if col == "Sustainable Alternative" else "dot"),
                    marker=dict(size=7),
                )
            )

    fig.add_vline(
        x=2025,
        line_width=2,
        line_dash="dash",
        line_color="#1F2933",
        annotation_text="Present (2025)",
        annotation_position="top left",
    )
    fig.add_vrect(x0=2025, x1=2060, fillcolor="rgba(27, 67, 50, 0.05)", line_width=0)

    fig.update_layout(
        **LIGHT_LAYOUT,
        title="Past, Present & Modelled Future Environmental Health Index (1990–2060)",
        xaxis_title="Year",
        yaxis_title="Environmental Sustainability Index (0–100)",
        height=410,
        margin=dict(l=20, r=20, t=55, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    )
    return fig


def build_nasa_monthly_precip_chart(monthly_precip: dict[str, float]) -> go.Figure | None:
    """Plot real NASA POWER monthly precipitation climatology (mm/day)."""
    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    vals = [monthly_precip.get(m) for m in months]
    if not any(v is not None for v in vals):
        return None
    df = pd.DataFrame({"Month": months, "Precipitation (mm/day)": [float(v or 0.0) for v in vals]})
    fig = px.bar(
        df,
        x="Month",
        y="Precipitation (mm/day)",
        title="NASA POWER Monthly Precipitation Climatology (1981–2020)",
        color_discrete_sequence=["#2D6A4F"],
    )
    fig.update_layout(**LIGHT_LAYOUT, height=320, margin=dict(l=20, r=20, t=45, b=20))
    return fig
