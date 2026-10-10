"""Shared navigation and view context. Data is not stored in a cross-user cache."""

from dataclasses import dataclass

import streamlit as st

from agririsk.config import ROOT, Settings
from agririsk.domain.schemas import EvidenceKind, Metric
from agririsk.services.evidence import list_locations
from agririsk.services.ingestion import ReleaseBundle, load_release


@dataclass(frozen=True)
class ViewContext:
    settings: Settings
    bundle: ReleaseBundle
    location_id: str
    year: int


def get_context() -> ViewContext:
    return st.session_state["view_context"]


def display(value: float | None, suffix: str = "", digits: int = 2) -> str:
    return f"{value:,.{digits}f}{suffix}" if value is not None else "Unavailable"


def run_app() -> None:
    st.set_page_config(page_title="AgriRisk evidence workbench", page_icon="🌾", layout="wide")
    try:
        settings = Settings.from_env()
        bundle = load_release(settings.manifest_path, settings.repo_root)
    except (OSError, ValueError):
        st.error(
            "The dataset release is unavailable. Validate the release before opening the workbench."
        )
        st.stop()
    locations = list_locations(bundle)
    if not locations:
        st.error("No supported provinces are available in this release.")
        st.stop()
    years = sorted(
        {
            obs.period_start.year
            for obs in bundle.records.observations
            if obs.metric == Metric.PRODUCTION and obs.period_start.year >= 2010
        }
    )
    if not years:
        st.error("No supported display years are available in this release.")
        st.stop()
    st.sidebar.title("AgriRisk")
    st.sidebar.caption("Agricultural risk and loss evidence")
    selected = st.sidebar.selectbox(
        "Province",
        locations,
        format_func=lambda item: item.display_name,
        key="province_filter",
    )
    year = st.sidebar.selectbox("Year", years, index=len(years) - 1, key="year_filter")
    st.sidebar.caption("Crop: palay · Ecosystem: total")
    st.sidebar.caption(f"Release: {bundle.manifest.release_id}")
    st.sidebar.caption(f"Profile: {settings.profile.value.replace('_', ' ')}")
    if bundle.manifest.evidence_kind == EvidenceKind.SYNTHETIC:
        st.warning(
            "SYNTHETIC DEMONSTRATION DATA — all values in this release are invented. "
            "Use this release to explore the workflow; it is not evidence about these provinces."
        )
    st.session_state["view_context"] = ViewContext(settings, bundle, selected.location_id, year)
    pages = [
        st.Page(str(ROOT / "agririsk/views/overview.py"), title="Region overview", default=True),
        st.Page(str(ROOT / "agririsk/views/province.py"), title="Province evidence"),
        st.Page(str(ROOT / "agririsk/views/intake.py"), title="Intake and review"),
    ]
    st.navigation(pages).run()
