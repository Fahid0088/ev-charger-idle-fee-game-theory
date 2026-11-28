"""Colours, the Plotly template "ev_light" and small HTML helpers (the look lives in assets/style.css)."""

from pathlib import Path

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

import config

ASSETS = Path(__file__).parent / "assets"
P = config.PALETTE

# Role names used by the pages, mapped onto the one light palette (config.PALETTE)
COLORS = {
    "bg": P["white"], "surface": P["tint05"], "surface_2": P["tint10"], "border": P["tint25"], "muted": P["strong"],
    "accent_2": P["tint45"], "text": P["text"], "primary": P["accent"], "danger": P["text"], "mid": P["mid"],
    "heading": P["heading"],
}
MEANING = config.MEANING
FONT = "'Segoe UI', Calibri, Arial, sans-serif"
SERIF = "Georgia, Cambria, 'Times New Roman', serif"


def register_template():
    """Register the light Plotly template and make it the default."""
    axis = {"gridcolor": P["tint10"], "zerolinecolor": P["tint25"], "linecolor": P["tint25"],
            "tickfont": {"color": P["text"]}, "title": {"font": {"color": P["text"]}}}
    layout = go.Layout(
        paper_bgcolor=P["white"], plot_bgcolor=P["white"],
        font={"family": FONT, "color": P["text"], "size": 13},
        title={"font": {"family": SERIF, "size": 16, "color": P["heading"]}, "x": 0.01},
        colorway=[P["heading"], P["tint45"], P["mid"], P["text"], P["strong"]],
        xaxis=axis, yaxis=axis, legend={"bgcolor": "rgba(0,0,0,0)", "font": {"color": P["text"]}},
        hoverlabel={"bgcolor": P["white"], "bordercolor": P["strong"], "font": {"family": FONT, "color": P["text"]}},
        margin={"l": 60, "r": 20, "t": 56, "b": 50},
    )
    pio.templates["ev_light"] = go.layout.Template(layout=layout)
    pio.templates.default = "ev_light"


def load_css():
    """Inject assets/style.css into the page."""
    css = (ASSETS / "style.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def html(text):
    """Render a piece of trusted HTML built by the helpers below."""
    st.markdown(text, unsafe_allow_html=True)


def hero(title, subtitle, kicker="Game Theory semester project"):
    """Page header: a small breadcrumb, the title, one plain sentence and a thin rule."""
    crumb = kicker.replace(" · ", " › ")
    html(f'<div class="page-head"><div class="crumb">{crumb}</div><h1>{title}</h1><p>{subtitle}</p></div>')


def kpi_card(label, value, delta_text="", good=None, sub=""):
    """One metric tile: label, value, an optional small line and the change in words (▲/▼ + better/worse)."""
    kind = "neutral"
    if good is not None:
        kind = "good" if good else "bad"
    change = f'<div class="change {kind}">{delta_text}</div>' if delta_text else ""
    small = f'<div class="sub">{sub}</div>' if sub else ""
    return f'<div class="tile"><div class="label">{label}</div><div class="value">{value}</div>{small}{change}</div>'


def compare_card(label, metric_value_p0, metric_value_p1, delta_text, good):
    """Metric tile for a P0 → P1 comparison: P1 large, P0 on the line underneath."""
    return kpi_card(label, metric_value_p1, delta_text, good, f"P0 {metric_value_p0} → P1")


def kpi_row(cards):
    """Lay metric tiles out in a wrapping grid."""
    html('<div class="tile-grid">' + "".join(cards) + "</div>")


def section_title(text, caption=""):
    """Section heading with an optional source / caption line."""
    sub = f'<div class="section-caption">{caption}</div>' if caption else ""
    html(f'<h3 class="section-title">{text}</h3>{sub}')


def badge(text, kind="info"):
    """Small rectangular tag: kind is pass, fail, info, p0, p1, urgent or flexible."""
    return f'<span class="tag {kind}">{text}</span>'


def pass_badge(ok, yes="PASS", no="FAIL"):
    """PASS / FAIL tag with a tick or a cross, so the word and the symbol say it, not only the colour."""
    if ok:
        return badge("✓ " + yes, "pass")
    return badge("✗ " + no, "fail")


def info_box(text, kind="info", title=""):
    """Note box; kind is info, warn or good."""
    head = f"<b>{title}.</b> " if title else ""
    html(f'<div class="note {kind}">{head}{text}</div>')


def what_it_shows(text):
    """The short figure note under every chart."""
    html(f'<div class="fig-note">Note: {text}</div>')


def style_fig(fig, title, x_title="", y_title="", height=380):
    """Title, axis titles with units, and a fixed height for one figure."""
    fig.update_layout(title=title, xaxis_title=x_title, yaxis_title=y_title, height=height)
    return fig
