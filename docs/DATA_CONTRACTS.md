# Data contracts

Executable contracts live in `agririsk/domain/schemas.py`. JSON parsing is strict and rejects unknown keys. Canonical currency values are Decimal strings, never binary floating-point money.

## Evidence types

| Type | Meaning |
| --- | --- |
| `SOURCE_REPORTED` | A value reported by a verified source, with its reporting grain preserved. |
| `DERIVED` | Deterministic arithmetic such as production divided by harvested area. |
| `MODEL_ESTIMATE` | A reference-model output or estimated shortfall. |
| `SYNTHETIC` | An invented development record or any output derived from synthetic inputs. |

Synthetic records cannot enter a source-reported release. National claims are country-level records; a province selection cannot change their scope. Source labels such as `Rice` remain available even when a reviewed canonical crop mapping is proposed.

## Canonical observations

Each observation includes identifiers for the observation, source and source record; location and administrative level; crop and ecosystem; period dates, type and completeness; metric, value and unit; evidence type, validity and review status; source page/table and sampling where relevant; and sharing scope.

| Metric | Unit |
| --- | --- |
| Production | `t` |
| Harvested area | `ha` |
| Annual rainfall | `mm` |
| Annual mean temperature | `degC` |
| Reported insurance claims | `PHP` |

A missing value is `null`, with status `MISSING`. Real zero values remain zero. Nonpositive harvested area cannot produce yield. A complete annual period is 1 January through 31 December. Production and area must match every reporting dimension used in the yield join.

The initial evidence service supports one annual series per province, crop, ecosystem and metric. Multiple period revisions or weather samples require an explicit selection rule; they are not silently averaged or overwritten.

## Prepared PSA CSV seam

The prepared CSV requires:

```text
location_id,admin_level,crop,ecosystem,year,period_complete,production_t,harvested_area_ha
```

This is a team normalization contract, not the official PSA export layout. Values are unscaled metric tonnes and hectares. Empty numeric cells mean missing. Source-specific flags must be translated before using this seam. Only complete annual periods are accepted. Verified geography mappings and official export reshaping are still required for real data.

## Releases

`releases/demo_synthetic_v1.json` points to the canonical records artifact and its SHA-256 hash. The scaffold accepts one records artifact per release, validates references and rejects duplicate or conflicting keys. Artifact paths cannot escape the repository root. All loaded observations must have public sharing scope.

The manifest's fixed date describes fixture creation, not a source retrieval date. Internal identifiers beginning with `demo-` are not official Philippine administrative codes.

## Review and exports

Candidates retain source labels, raw units, page evidence and extraction mode. The demonstration candidate is explicitly manual and synthetic. Acceptance requires a reviewer identifier and note, verified currency scaling and no unresolved issues. Final decisions cannot be overwritten; corrections need a new candidate revision.

Accepted observations remain in local review storage until a new release is explicitly prepared. JSON exports include the selected evidence, source inputs, training lineage and manifest. CSV exports contain source observations with their units and evidence types. Text cells are escaped against spreadsheet formula injection. Restricted observations are blocked before JSON or CSV serialization.
