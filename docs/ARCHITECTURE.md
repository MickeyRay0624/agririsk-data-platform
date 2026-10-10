# Architecture

The first release is a single Python application. Streamlit owns display and user interaction; domain and service modules own calculations and state changes. A separate HTTP backend is deferred until a partner workflow requires it.

```mermaid
flowchart LR
    S[Prepared source inputs] --> V[Contract and grain validation]
    V --> R[Versioned release and hashes]
    R --> E[Evidence and calculation services]
    E --> U[Streamlit views]
    E --> X[JSON, CSV and evidence brief]
    P[Public report pages] --> A[LLM adapter boundary]
    A --> C[Candidate facts]
    C --> H[Human review]
    H --> DB[Local SQLite review store]
    DB --> N[Explicit preparation of a new release]
```

## Implemented foundation

- Three Streamlit pages share a release and province/year selection.
- Pydantic contracts reject unknown fields and incompatible units.
- Release loading checks hashes, identifiers, reporting levels, duplicate semantic keys and public sharing scope.
- Matched production and harvested area produce a yield derivation. Missing values and zero are distinct.
- The default reference fits prior ten calendar years with at least eight valid observations. It excludes the target and future years.
- A five-year median reference provides method sensitivity. Neither method establishes disaster causality.
- Weather helpers preserve documented missing-value sentinels and enforce calendar-aware completeness.
- Manual candidate acceptance checks evidence, currency scale and unresolved issues. SQLite commits the review and accepted observation in one transaction.
- Exports preserve evidence types, release hashes, source records and model training inputs.
- A read-only viewer profile blocks review mutation in the service layer.

The bundled dataset is entirely synthetic. PSA CSV normalization accepts a **prepared team CSV**, not a raw PxWeb export. The POWER helper normalizes already verified daily series; it does not fetch or independently verify a live endpoint. The PDF helper extracts bounded local page text. The LLM module defines a provider interface and candidate validation, with live extraction disabled.

## Extension points

1. Implement official PSA acquisition and a versioned geography crosswalk before replacing the synthetic release.
2. Retrieve and verify climate parameter metadata, coordinates, source resolution and sampling before normalizing weather.
3. Implement a selected model provider against `LLMAdapter`, retaining page evidence, bounded requests and human review.
4. Prepare a new immutable release from accepted public records; review decisions do not mutate existing releases.
5. Add an authenticated service layer and protected persistence before receiving partner data.

## Verification

GitHub Actions installs the tested dependency lock, runs Ruff, validates the synthetic release and runs pytest. UI checks exercise all three pages using Streamlit AppTest. Local execution and CI are checks of the framework; they do not validate a disaster-loss or credit model.

Implementation references: [Streamlit navigation](https://docs.streamlit.io/develop/api-reference/navigation/st.navigation), [Streamlit AppTest](https://docs.streamlit.io/develop/api-reference/app-testing/st.testing.v1.apptest), [Pydantic models](https://pydantic.dev/docs/validation/latest/concepts/models/).
