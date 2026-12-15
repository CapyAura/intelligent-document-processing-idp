# SV2 Frontend (`src/web/`)

Vanilla HTML, CSS, and JavaScript frontend for the Intelligent Document Processing (IDP) system, implementing **API contract v0.8** (`docs/architecture/api-contract.md`).

## Run Locally

Start a static HTTP server from the **repository root** so the frontend can load `config/query-config.json` directly:

```powershell
python -m http.server 8000
```

Then open in a browser:

```text
http://localhost:8000/src/web/
```

## Files

- `index.html`: Semantic page structure (upload form, processing workflow tracker, results & error view).
- `style.css`: Responsive layout and distinct visual states (high confidence, low confidence including `0%`, missing `null` result, and errors).
- `config.sample.js`: Safe example configuration (`apiBaseUrl` placeholder, `useMockApi: true`).
- `config.js`: Local configuration (listed in `.gitignore`; never commit).
- `mock-api.js`: Mock API implementing `POST /documents`, simulated `PUT` upload, `POST /documents/{docId}/analyze`, `GET /documents/{docId}`, `FAILED` state, and all 9 contract error envelopes.
- `api-client.js`: Thin transport abstraction separating UI logic from Mock API vs future real `fetch()` integration.
- `app.js`: UI event handling, file validation (without hard-coding 5 MB), workflow orchestration, and rendering.
