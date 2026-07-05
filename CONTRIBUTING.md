# Contributing to asm-api

## Scope

`asm-api` exposes `asm_core.Image` through FastAPI. Keep it thin: orchestration, validation, schemas, and HTTP behavior belong here. Core analysis logic belongs in `asm-core`.

## Rules

- Preserve read-only semantics for original images.
- Do not add direct image writing features.
- Keep extraction restricted to `exports/`.
- Document any API contract changes in `README.md` and `CHANGELOG.md`.

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Validation

- Run `python -m compileall src tests`.
- Run `python -m pytest`.
- Verify `uvicorn asm_api.main:app --app-dir src --reload` starts correctly.

## Pull requests

- Note whether the change affects schemas, services, CORS, extraction routing, or error handling.
- Include request and response examples when API behavior changes.
