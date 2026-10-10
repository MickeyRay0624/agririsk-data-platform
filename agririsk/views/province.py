import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from agririsk.services.evidence import get_province_evidence
from agririsk.services.export import evidence_brief, export_csv, export_json
from agririsk.ui import ViewContext, display, get_context


def render(context: ViewContext) -> None:
    evidence = get_province_evidence(context.bundle, context.location_id, context.year)
    result = evidence.estimate
    st.title("Province evidence")
    st.subheader(f"{evidence.location.display_name} · {context.year}")
    columns = st.columns(3)
    columns[0].metric("Input yield", display(result.observed_yield_t_ha, " t/ha"))
    columns[1].metric("Trend reference", display(result.reference_yield_t_ha, " t/ha"))
    columns[2].metric(
        "Yield shortfall proxy",
        display(
            result.yield_shortfall_fraction * 100
            if result.yield_shortfall_fraction is not None
            else None,
            "%",
        ),
    )
    if result.reason:
        st.info(result.reason)
    visible = [point for point in evidence.yield_series if point.year >= 2010]
    references = [
        get_province_evidence(
            context.bundle, context.location_id, point.year
        ).estimate.reference_yield_t_ha
        for point in visible
    ]
    figure = go.Figure(
        [
            go.Scatter(
                x=[point.year for point in visible],
                y=[point.value_t_ha for point in visible],
                name="Input yield",
                mode="lines+markers",
                connectgaps=False,
            ),
            go.Scatter(
                x=[point.year for point in visible],
                y=references,
                name="Prior-only trend reference",
                mode="lines",
                connectgaps=False,
            ),
        ]
    )
    figure.update_layout(
        xaxis_title="Year",
        yaxis_title="Yield (t/ha)",
        template="plotly_white",
        margin=dict(l=30, r=20, t=20, b=30),
    )
    st.plotly_chart(figure, width="stretch")
    with st.expander("Reference method and sensitivity", expanded=True):
        st.write(f"Method: `{result.method_version}`")
        st.write("Training years: " + (", ".join(map(str, result.training_years)) or "Unavailable"))
        st.write(
            "Alternate five-year median reference: "
            + display(result.alternate_reference_t_ha, " t/ha")
        )
        st.write(
            "Alternate shortfall proxy: "
            + display(
                result.alternate_shortfall_fraction * 100
                if result.alternate_shortfall_fraction is not None
                else None,
                "%",
            )
        )
        st.caption(
            "Differences across references describe method sensitivity, not a confidence interval."
        )
    st.subheader("Climate context")
    climate = st.columns(3)
    climate[0].metric("Annual rainfall", display(evidence.climate.rainfall_mm, " mm", 0))
    climate[1].metric("Mean temperature", display(evidence.climate.mean_temperature_c, " °C"))
    climate[2].metric(
        "Rainfall standardized anomaly", display(evidence.climate.rainfall_standardized_anomaly)
    )
    st.caption(
        f"Sampling: {evidence.climate.sampling_method or 'Unavailable'}. "
        "The annual anomaly is descriptive; it is not SPI or SPEI."
    )
    with st.expander("Source observations and provenance"):
        rows = [
            {
                "Observation": obs.observation_id,
                "Metric": obs.metric.value,
                "Value": str(obs.value) if obs.value is not None else None,
                "Unit": obs.unit.value,
                "Source": obs.source_id,
                "Evidence type": obs.evidence_kind.value,
                "Status": obs.data_status.value,
            }
            for obs in evidence.selected_observations
        ]
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
        st.caption(f"Release hash: {evidence.release_hash}")
    st.subheader("Export evidence")
    downloads = st.columns(3)
    stem = f"{context.location_id}_{context.year}"
    downloads[0].download_button(
        "Evidence JSON",
        export_json(evidence, context.bundle),
        file_name=f"{stem}.json",
        mime="application/json",
    )
    downloads[1].download_button(
        "Source CSV", export_csv(evidence, context.bundle), file_name=f"{stem}.csv", mime="text/csv"
    )
    downloads[2].download_button(
        "Evidence brief", evidence_brief(evidence), file_name=f"{stem}.md", mime="text/markdown"
    )
    for limitation in evidence.limitations:
        st.caption(limitation)


if __name__ == "__main__":
    render(get_context())
