# AgriRisk Data Platform

A runnable foundation for an agricultural risk and loss evidence workbench for smallholder insurance and rural credit, starting with Philippine rice production. Prepared for the Bangkok Bytes AI Hackathon on 10 October 2026.

The product brings public yield and climate observations into a traceable workflow for insurers, rural lenders and agricultural analysts. It separates observed data, estimated yield shortfalls and reported insurance claims so users can see what each result means and inspect its source.

## Project status

The repository contains a working Streamlit application, typed data contracts, deterministic calculations, immutable release validation, local review storage, exports and GitHub Actions CI. The bundled release contains **invented synthetic data** for three provinces. It must not be presented as PSA, NASA or insurance evidence.

Public data retrieval, verified geography mappings, live AI extraction and protected partner-data workflows remain follow-up work. The Word documents are the design baseline, including features beyond this initial foundation.

## Run locally

Use Python 3.12 from the repository root:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock
python -m pip install -e . --no-deps
cp .env.example .env
python -m streamlit run app.py
```

Open the local URL printed by Streamlit. On Windows, create the environment with `py -3.12 -m venv .venv` and activate with `.venv\Scripts\Activate.ps1` in PowerShell. No API key is needed for the bundled demonstration.

The application has three pages: **Region overview**, **Province evidence** and **Intake and review**. Select a province and year in the sidebar, inspect the reference method, and download JSON, source CSV or a deterministic evidence brief. The review page uses a manually prepared synthetic national claims example, preserving its reporting scope.

## Commands

```bash
python -m agririsk.cli validate-release
python -m agririsk.cli export --location demo-isabela --year 2023 --format json --output runtime/isabela_2023.json
python -m ruff check .
python -m ruff format --check .
python -m pytest
```

`make run`, `make check` and `make validate` are convenience wrappers after activating the environment. To recreate the same fixture, run `python scripts/build_demo_release.py`.

Set `APP_PROFILE=public_viewer` to disable review mutations. The default `local_operator` profile is a local demonstration mode, not an authenticated multiuser deployment. `.env`, runtime SQLite files, internal workbooks and document QA artifacts are ignored by Git.

## Repository layout

```text
app.py                         Streamlit entry point
agririsk/
  domain/                      Schemas, metric definitions and arithmetic
  services/                    Release loading, estimation, evidence, review and export
  adapters/                    Prepared source inputs, PDF parsing and LLM interface
  views/                       Three application pages
  config.py                    Environment settings and execution profiles
  storage.py                   Transactional local review storage
  cli.py                       Release validation and evidence export
data/demo_synthetic/           Reproducible invented records
releases/                      Release manifest and artifact hashes
scripts/                       Fixture generation
tests/                         Calculation, release, review, export and UI checks
docs/                          Architecture, contracts and development backlog
outputs/                       English product and technical documents
.github/                       CI, pull request template and issue templates
```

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

See [work allocation](docs/WORK_ALLOCATION.md), [architecture](docs/ARCHITECTURE.md), [data contracts](docs/DATA_CONTRACTS.md), [development backlog](docs/BACKLOG.md), [contribution guide](CONTRIBUTING.md) and [source attribution](ATTRIBUTION.md).
