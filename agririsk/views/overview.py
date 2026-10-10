import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from agririsk.services.evidence import get_province_evidence, list_locations
from agririsk.ui import ViewContext, get_context


def render(context: ViewContext) -> None:
    st.title("Region overview")
    st.write("Compare compatible province evidence and inspect the inputs behind each estimate.")
    rows = []
    figure = go.Figure()
    for location in list_locations(context.bundle):
        evidence = get_province_evidence(context.bundle, location.location_id, context.year)
        result = evidence.estimate
        rows.append(
            {
                "Province": location.display_name,
                "Input yield (t/ha)": result.observed_yield_t_ha,
                "Trend reference (t/ha)": result.reference_yield_t_ha,
                "Yield shortfall proxy (%)": (
                    result.yield_shortfall_fraction * 100
                    if result.yield_shortfall_fraction is not None
                    else None
                ),
                "Annual rainfall (mm)": evidence.climate.rainfall_mm,
                "Reference status": result.status.value,
                "Availability note": result.reason or "Prior-history reference available",
            }
        )
        visible = [point for point in evidence.yield_series if point.year >= 2010]
        figure.add_trace(
            go.Scatter(
                x=[point.year for point in visible],
                y=[point.value_t_ha for point in visible],
                name=location.display_name,
                mode="lines+markers",
                connectgaps=False,
            )
        )
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    figure.update_layout(
        title="Annual input yield",
        xaxis_title="Year",
        yaxis_title="Yield (t/ha)",
        template="plotly_white",
        margin=dict(l=30, r=20, t=50, b=30),
    )
    st.plotly_chart(figure, width="stretch")
    st.caption(
        "Yield is production divided by matched harvested area. "
        "Missing estimates remain unavailable."
    )
    st.info(
        "A yield shortfall proxy does not establish disaster causality, an insurance payout "
        "or a lending decision. National claims remain separate from province estimates."
    )


if __name__ == "__main__":
    render(get_context())
