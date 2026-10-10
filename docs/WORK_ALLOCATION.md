# Two-owner work allocation

Use two workstreams: **Owner A owns report generation and export**, and **Owner B owns the rest of the platform**. Names are to be filled in by the team. This allocation supersedes the earlier multi-role delivery split for the next build stage.

## Responsibility table

| Area | Owner A — Reports and export | Owner B — Platform and data |
| --- | --- | --- |
| Primary outcome | A readable, source-linked agricultural evidence report that users can download | A working platform that supplies reliable, typed evidence to the report generator |
| Data and calculations | Consume supplied results and preserve their values, units and evidence types | Acquire and normalize PSA/climate data; verify geography, periods and units; calculate yield, reference, shortfall and climate context |
| Report content | Build sections for the selection, results, climate context, sources, method sensitivity and limitations | Supply the structured facts, method identifiers, provenance, coverage and missing-data reasons |
| RAG and narrative generation | Optionally retrieve approved public passages for definitions, methodology and contextual explanations; produce citations and a constrained narrative | Supply approved source metadata/text and access rules; keep numerical calculation and source-fact acceptance in platform services |
| Export formats | Maintain JSON/CSV exports; generate Markdown and PDF reports; preserve provenance and synthetic labels | Supply a frozen release and ensure the selected evidence can be reproduced |
| Interface | Build a reusable report preview/export component | Own application navigation, filters, overview, province evidence, intake/review and integration of the report component |
| Source report intake | Consume accepted facts or approved document passages | Own PDF source parsing, insurance-fact extraction, candidate review and accepted-record storage |
| Configuration and persistence | State report/provider settings needed and return report artifacts | Own shared settings, SQLite, release manifests, execution profiles and runtime setup |
| Tests and delivery | Check report numbers, citations, missing states, export files and generation fallback | Check ingestion, calculations, permissions, page behavior, integration and GitHub CI |

## File ownership

| Owner | Existing files | Planned additions |
| --- | --- | --- |
| A | `agririsk/services/export.py`, `tests/test_export.py` | `agririsk/services/reporting.py`, `agririsk/domain/report_schemas.py`, `agririsk/adapters/report_rag.py`, `agririsk/adapters/report_llm.py`, `agririsk/views/report_panel.py`, report templates and report tests |
| B | `app.py`, `agririsk/ui.py`, shared configuration/storage, existing domain contracts and metrics, evidence/estimation/ingestion/review services, existing source adapters, the three current views, release/data files and CI | Verified source retrieval, geography mappings, source metadata and integration tests |

Planned files are proposals, not implementations already present in the repository. The existing `agririsk/adapters/llm.py` is a **source-fact extraction interface** owned by B; report narration belongs in A's separate adapter. B integrates A's component into `agririsk/views/province.py`, so both owners do not edit the same view independently.

## Handoff contract

B supplies the existing `ProvinceEvidence` and `ReleaseBundle` from:

```python
bundle = load_release(settings.manifest_path, settings.repo_root)
evidence = get_province_evidence(bundle, location_id, target_year)
```

These are the report's authoritative numerical inputs. The handoff includes:

| Input | What A uses it for |
| --- | --- |
| Province, crop, ecosystem and target year | Report title, scope and selection |
| Release ID/hash and evidence type | Reproducibility and visible synthetic/source status |
| Input yield, reference, shortfall and alternate reference | Results and method sensitivity |
| Climate values, sampling method and normal years | Weather context with its spatial and temporal limits |
| Availability status and reasons | Explicit unavailable sections instead of fabricated zero values |
| Source records, metadata and training observation IDs | Source appendix, citations and lineage |
| Accepted national insurance records, if available | A separate national context section; never province-level validation |

A preserves the existing `export_json(evidence, bundle)` and `export_csv(evidence, bundle)` contracts. For report rendering, agree on a new boundary before implementation:

```text
generate_report(evidence, bundle, use_rag=False) -> ReportDocument
export_report(document, format="pdf" | "markdown") -> ReportArtifact
```

This is a proposed interface. `ReportArtifact` should include a filename, MIME type, content, release ID/hash, generation mode and citations. B calls these functions from the interface; A owns their implementation. Shared evidence-schema changes require agreement before either owner changes the handoff.

## RAG boundary

RAG is optional enrichment. A can retrieve approved public document passages to explain definitions, methods, insurance context and data limitations. Each passage retains a source ID, page/section, title, URL where available and document version/hash.

Numbers come from the structured evidence package. Report generation must not recalculate yield, invent missing values, turn national claims into province claims or describe a yield proxy as established disaster loss. A retrieved document cannot override the selected release or its method assumptions. Pending extraction candidates are not accepted source facts.

If retrieval or the model is unavailable, produce the deterministic report from the same evidence. Keep generation mode visible as `deterministic` or `rag_assisted`. The RAG corpus uses approved public material; the supplied internal FAO workbooks are not a default indexing corpus or external model input.

## Delivery checkpoints

| Checkpoint | A delivers | B delivers | Integration check |
| --- | --- | --- | --- |
| 1 — Contract first | Report outline, output formats and proposed component interface | One sample evidence payload and the frozen release | Agree on inputs, missing states and file ownership |
| 2 — Core report | Deterministic Markdown/PDF report, existing JSON/CSV support | Stable data/calculation services and the three-page workflow | A complete report can be downloaded for one province/year |
| 3 — Enrichment | Optional RAG narrative with source citations and deterministic fallback | Verified public-source inputs and accepted context records as available | Citations resolve and report numbers match platform results |
| 4 — Demo freeze | Final sample reports and report/export checks | Integrated application, release manifest and passing CI | Both owners rehearse the same release and offline fallback |

Start independently with the bundled synthetic release. Move to verified public data when B has prepared an accepted release. If time is limited, complete the core report and platform integration before adding RAG. A polished deterministic report is the minimum report deliverable; retrieval-enhanced narration is an additional capability.

## Acceptance criteria

**A is complete when:** the selected province/year produces a readable report; PDF and Markdown can be exported; current JSON/CSV exports still work; every reported quantity matches the supplied evidence; source/method references and limitations remain visible; unavailable values and synthetic records are labelled; and a model/retrieval failure still yields a deterministic report.

**B is complete when:** the platform supplies the agreed typed payload; source grain, units and completeness are checked; references remain prior-only; review decisions and public-viewer restrictions work; A's component is connected to the selected province/year; the frozen release is reproducible; and the relevant checks and CI pass.

**Joint completion:** one user selects a province/year, inspects the evidence, previews the report and downloads it from the same release. The report's figures, source scope and labels agree with the dashboard.
