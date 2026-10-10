import streamlit as st

from agririsk.services.review import review_candidate
from agririsk.storage import ReviewRepository
from agririsk.ui import ViewContext, get_context


def render(context: ViewContext) -> None:
    st.title("Intake and review")
    st.write("Check source evidence, units and reporting scope before accepting a candidate fact.")
    st.info(
        "This release contains a manually prepared synthetic review example. "
        "Live AI extraction and public report uploads are not connected yet."
    )
    if not context.settings.can_review:
        st.caption("Public viewer: review decisions are disabled.")
    repository = (
        ReviewRepository(context.settings.sqlite_path) if context.settings.can_review else None
    )
    for candidate in context.bundle.records.candidates:
        decision = repository.decision_for(candidate.candidate_id) if repository else None
        with st.expander(
            "National Philippines insurance context · synthetic example", expanded=True
        ):
            st.write(
                f"**Source label:** {candidate.crop_raw} · "
                f"**Reporting level:** {candidate.aggregation_level.value}"
            )
            st.write(f"**Source amount:** {candidate.raw_value} {candidate.raw_unit}")
            st.write(f"**Canonical amount:** {candidate.value:,.0f} {candidate.unit.value}")
            st.caption(
                f"Page {candidate.source_page} · {candidate.source_table} · Manual extraction"
            )
            st.text(candidate.evidence_excerpt)
            st.caption(
                "National claims are not province claims "
                "and will not change with the province filter."
            )
            if decision:
                st.success(f"Final decision: {decision}. The input release remains immutable.")
                continue
            if context.settings.can_review:
                with st.form(f"review:{candidate.candidate_id}"):
                    actor = st.text_input(
                        "Reviewer identifier", key=f"actor:{candidate.candidate_id}"
                    )
                    choice = st.radio(
                        "Decision",
                        ["Accept", "Reject"],
                        horizontal=True,
                        key=f"decision:{candidate.candidate_id}",
                    )
                    reason = st.text_area("Review note", key=f"reason:{candidate.candidate_id}")
                    submitted = st.form_submit_button("Save review")
                if submitted:
                    try:
                        review_candidate(
                            context.settings,
                            context.bundle,
                            candidate.candidate_id,
                            "accept" if choice == "Accept" else "reject",
                            actor,
                            reason,
                        )
                        st.success(
                            "Review saved locally. Accepted facts retain "
                            "their source and reporting scope."
                        )
                        st.rerun()
                    except (ValueError, PermissionError) as error:
                        st.error(str(error))
    st.caption(
        "To correct a candidate, create a new revision and preserve the original. "
        "Accepted facts enter a new release only after explicit release preparation."
    )


if __name__ == "__main__":
    render(get_context())
