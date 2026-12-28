# Contributing to RoadEye

Thank you for contributing to RoadEye. We follow a disciplined branch-and-PR engineering workflow.

## Branching & Commit Conventions

1. Branch from `main` using a descriptive prefix:
   - `feat/<module>-<short-description>`
   - `fix/<module>-<short-description>`
   - `docs/<topic>`
   - `test/<module>`
   - `infra/<component>`
2. Write clear Conventional Commits messages:
   - `feat(detection): add OpenCV crack segmentation overlay`
   - `fix(maintenance): enforce valid work-order state transitions`
   - `test(severity): add scoring breakdown unit tests`
3. Every Pull Request must include:
   - Clear objective and scope
   - List of implemented changes
   - Automated test verification output
   - Review checklist confirming no fabricated metrics or hardcoded secrets

## Running Quality Checks

Backend & AI Engine:
```bash
pytest
ruff check backend ai_engine
```

Frontend:
```bash
cd frontend
npm run typecheck
npm run test
npm run build
```

## Security Policy
- Never commit `.env` files, API keys, passwords, or private certificates.
- Validate all uploaded media extensions, MIME types, and byte limits on the backend.
- Enforce role-based permissions server-side on every endpoint.
