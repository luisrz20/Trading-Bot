# Security Policy

## Tier classification
This project is classified as **Tier 2** (personal app with external AI API, no payment data).
Controls applied per FactorIA standard Capa 1 + Capa 2 Modules A, D, L, M.

## Reporting a vulnerability
If you find a security issue, do NOT open a public GitHub issue.
Contact the project owner directly with details.

## Security controls in place
- Secrets via `.env` only — never in source code
- JWT auth with short expiry (30 min) + jti
- Rate limiting on all endpoints
- Input validation with Pydantic schemas + whitelist
- SQL injection prevention via SQLAlchemy ORM
- Security HTTP headers (CSP, HSTS, X-Frame-Options, nosniff, Permissions-Policy)
- CORS restricted to specific origins
- Gitleaks secret scanning in pre-commit + CI
- Claude API daily spend limit enforced in code
- Structured logging — no PII in logs
