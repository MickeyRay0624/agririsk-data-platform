# Development backlog

This is the handoff for the next implementation stage. Agree on owners before starting; the roles do not presume teammates' skills.

| Workstream | Next deliverable | Completion evidence |
| --- | --- | --- |
| Domain and data | Confirm the province/crop/year slice and official source definitions | Source table IDs, dimensions, geography crosswalk, access and reuse notes |
| Data acquisition | Retrieve matched official PSA production and area | Immutable originals, prepared canonical records, hashes and coverage checks |
| Climate | Add verified NASA POWER retrieval or polygon-weighted rainfall | Parameter metadata, units, fill values, coordinates/resolution and completeness results |
| AI and review | Connect one public report and a chosen model provider | Typed candidates with matching page evidence, bounded calls and review records |
| Interface | Replace the fixture with accepted public data and improve missing states | All three pages render from a verified release; exports retain limitations |
| Validation and pitch | Reconcile arithmetic, evaluate reference behavior and rehearse offline | Recorded checks, clear unresolved gaps and a stable demo release |

## Suggested first issues

1. **Verify PSA annual palay acquisition:** record production/area table codes, select matched dimensions and prove annual completeness.
2. **Build the province crosswalk:** verify official geography codes; retain boundary/source versions without guessing codes from names.
3. **Implement climate retrieval:** retrieve outside page rendering; verify metadata, retries and representative-cell labelling.
4. **Connect the public PCIC report:** keep regional coverage separate from national commodity claims and verify units/page references.
5. **Implement one LLM provider:** strict candidate JSON, source evidence verification, bounded calls and manual failure path.
6. **Prepare the first public-data release:** review provenance and redistribution terms, freeze hashes and remove synthetic labels only for verified source records.
7. **Add reference-model evaluation:** rolling prior-only tests and baseline sensitivity; do not call national claims a province validation label.

Future work includes seasonal crop calendars, destroyed-area records, compatible private claims, authenticated partner workflows and separately validated credit models. They are outside the current scaffold.
