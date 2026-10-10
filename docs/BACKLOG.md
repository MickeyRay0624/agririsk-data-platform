# Development backlog

This is the handoff for the next implementation stage. The current division uses two owners: A for report generation/export, with optional RAG, and B for the rest of the platform. See the [work allocation](WORK_ALLOCATION.md) for file ownership, interfaces and acceptance criteria. Names remain to be assigned by the team.

| Owner | Workstream | Next deliverable | Completion evidence |
| --- | --- | --- | --- |
| A | Reports and export | Deterministic report, PDF/Markdown output and maintained JSON/CSV exports | Downloaded report matches the selected evidence and preserves sources, methods and limitations |
| A | Optional report RAG | Retrieve approved public context and generate a cited narrative | Citations resolve, numbers remain unchanged and deterministic fallback works |
| B | Domain and data | Confirm the province/crop/year slice and official source definitions | Source table IDs, dimensions, geography crosswalk, access and reuse notes |
| B | Data acquisition | Retrieve matched official PSA production and area | Immutable originals, prepared canonical records, hashes and coverage checks |
| B | Climate | Add verified NASA POWER retrieval or polygon-weighted rainfall | Parameter metadata, units, fill values, coordinates/resolution and completeness results |
| B | Source-fact extraction and review | Connect one public report and a chosen extraction provider | Typed candidates with matching page evidence, bounded calls and review records |
| B | Interface and integration | Replace the fixture with accepted public data and connect A's report component | All three pages and report downloads use the same selected evidence/release |
| A + B | Validation and pitch | Reconcile arithmetic, report citations and exports; rehearse offline | Recorded checks, clear unresolved gaps and a stable demo release |

## Suggested first issues

1. **Verify PSA annual palay acquisition:** record production/area table codes, select matched dimensions and prove annual completeness.
2. **Build the province crosswalk:** verify official geography codes; retain boundary/source versions without guessing codes from names.
3. **Implement climate retrieval:** retrieve outside page rendering; verify metadata, retries and representative-cell labelling.
4. **Connect the public PCIC report:** keep regional coverage separate from national commodity claims and verify units/page references.
5. **Implement one LLM provider:** strict candidate JSON, source evidence verification, bounded calls and manual failure path.
6. **Prepare the first public-data release:** review provenance and redistribution terms, freeze hashes and remove synthetic labels only for verified source records.
7. **Add reference-model evaluation:** rolling prior-only tests and baseline sensitivity; do not call national claims a province validation label.
8. **Build downloadable evidence reports:** Owner A consumes the typed evidence payload, generates Markdown/PDF and preserves existing structured exports.
9. **Add optional report RAG:** Owner A retrieves approved public context, retains citations and falls back to deterministic report generation.

Future work includes seasonal crop calendars, destroyed-area records, compatible private claims, authenticated partner workflows and separately validated credit models. They are outside the current scaffold.
