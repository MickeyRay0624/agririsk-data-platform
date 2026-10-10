# AgriRisk Data Platform

A proposed agricultural risk and loss evidence workbench for smallholder insurance and rural credit, starting with Philippine rice production. Prepared for the Bangkok Bytes AI Hackathon on 10 October 2026.

The product brings public yield and climate observations into a traceable workflow for insurers, rural lenders and agricultural analysts. It separates observed data, estimated yield shortfalls and reported insurance claims so users can see what each result means and inspect its source.

## Project status

The product requirements and technical specification are complete. Application implementation and data pipeline validation are the next stage. The documents describe the proposed build and acceptance checks; they do not represent an implemented or validated insurance or credit model.

## Documentation

| Document | Contents |
| --- | --- |
| [Product requirements](outputs/AgriRisk_Product_Requirements.docx) | Users, product scope, three core workflows, functional requirements, acceptance criteria, proposed team roles and hackathon delivery plan. |
| [Technical specification](outputs/AgriRisk_Technical_Specification.docx) | Architecture, source adapters, data contracts, estimation methods, AI extraction and human review, service interfaces, access controls, test plan and implementation handoff. |

## Initial prototype

- Focus on Philippine palay, with three provisional provinces selected after checking source completeness.
- Combine Philippine Statistics Authority production and harvested-area data with public climate observations.
- Show a province overview, an evidence detail view and a data intake/review workflow.
- Calculate a clearly labelled trend-based yield shortfall proxy with method sensitivity and source provenance.
- Extract facts from a public PCIC insurance report into a review queue, with page evidence and explicit approval before storing accepted facts.
- Export a reproducible evidence brief and numeric data from a frozen public snapshot.

The proposed stack is Python, Streamlit, pandas, NumPy, Plotly, Pydantic and SQLite, with a provider-neutral language-model adapter for public report extraction.

## Evidence boundaries

Yield shortfall estimates are proxies. They are not observed farm losses, insurance payouts or established disaster-attributable losses. The referenced PCIC report provides national claims by commodity and regional coverage; it does not provide province-level claims for validating the prototype estimates.

The supplied FAO frameworks informed requirements and indicator definitions. Original internal workbooks remain local reference material and are excluded from the repository. A future credit model or private claims pilot requires compatible partner data and separate validation.

## Implementation milestones

1. Confirm crop definitions, province identifiers, compatible annual periods and available public data.
2. Normalize the source data and freeze a versioned snapshot with units, lineage and completeness flags.
3. Implement and verify the deterministic yield and climate calculations.
4. Build the three views and connect them to the frozen snapshot.
5. Add public report extraction, evidence review and export.
6. Run the acceptance checks and rehearse the demonstration with an offline fallback.

The detailed contracts, formulas, worked examples and verification criteria are in the technical specification.
