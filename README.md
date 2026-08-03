# Authorized Web Security Scanner

A defensive web security platform for assessing websites and web applications that the user owns or is explicitly authorized to test.

> **Current status:** Phase 1 repository foundation and Phase 2 backend core infrastructure
> are complete. Phase 3 authentication and user-account workflows are implemented; scanner
> product workflows remain planned and disabled.

---

## Project Overview

The Authorized Web Security Scanner will provide a controlled workflow for:

1. Creating a secure user account.
2. Adding a website or web application as a target.
3. Verifying ownership or authorization.
4. Defining an approved scan scope.
5. Running safe passive security checks.
6. Monitoring scan progress.
7. Reviewing findings and supporting evidence.
8. Receiving remediation guidance.
9. Generating private PDF reports.
10. Reviewing historical scan activity.

The project is intended for defensive security, software-engineering education, and authorized testing.

It is not intended to provide unrestricted offensive scanning.

---

## Security Boundary

Only scan systems that you own or have explicit authorization to test.

The project must not be used for:

- Unauthorized third-party scanning.
- Internet-wide scanning.
- Password attacks.
- Credential stuffing.
- Denial-of-service testing.
- Destructive payloads.
- Data modification.
- Malware delivery.
- Persistence.
- Stealth or evasion.
- Security-control bypass.

Active scanning will remain disabled until all required authorization, scope, SSRF, rate-limit, audit, worker, and emergency-control gates pass.

---

## Planned Core Features

### Account Security

- Registration.
- Email verification.
- Secure login.
- Short-lived access credentials.
- Revocable refresh sessions.
- Password reset.
- Role-based authorization.
- Account suspension.

### Target Management

- User-owned targets.
- URL normalization.
- Safe scheme and port validation.
- Target status.
- Soft deletion.
- Target verification.

### Target Verification

Planned methods:

- DNS TXT record.
- Hosted verification file.
- HTML meta tag.

### Scan Scope

- Exact hostname.
- Explicit subdomain rules.
- Included paths.
- Excluded paths.
- Allowed ports.
- Request budget.
- Time budget.
- Concurrency limit.
- Redirect limit.
- Response-size limit.

### Passive Scanner

The initial scanner release will focus on controlled passive checks such as:

- HTTP security headers.
- HTTPS behavior.
- TLS certificate metadata.
- Cookie security attributes.
- Redirect behavior.
- Safe server-metadata analysis.
- Carefully reviewed public-resource checks.

### Scan Processing

- Asynchronous Celery workers.
- PostgreSQL as the source of truth.
- Redis as the message broker and short-lived coordination layer.
- Scan progress.
- Scan events.
- Cancellation.
- Idempotent worker execution.
- Failure recovery.

### Findings

Every finding will include:

- Severity.
- Confidence.
- Validation status.
- Affected location.
- Description.
- Impact.
- Recommendation.
- Sanitized evidence.
- Detector identity.
- Review status.

### Reports

- Versioned PDF reports.
- Private storage.
- Authorized downloads.
- Checksums.
- Executive summary.
- Scope and methodology.
- Detailed findings.
- Remediation guidance.
- Scanner limitations.

### Administration

- User suspension.
- Target blocking.
- Audit-log review.
- Worker and queue health.
- Global scan disable.
- Active-scan disable.
- Safe system status.

---

## Planned Architecture

```text
React + TypeScript Frontend
            ↓
Django REST API
            ↓
Application and Domain Services
            ↓
PostgreSQL
            ↓
Redis + Celery Workers
            ↓
Safe Transport Gateway
            ↓
Authorized Target
```

The initial architecture is a:

```text
Modular Monolith with Asynchronous Workers
```

Microservices are not required for the first release.

---

## Planned Technology Stack

### Frontend

- React.
- TypeScript.
- Vite.
- Tailwind CSS.
- React Router.
- TanStack Query.
- React Hook Form.
- Schema validation.
- Vitest.
- Testing Library.
- Playwright.

### Backend

- Python.
- Django.
- Django REST Framework.
- PostgreSQL.
- Celery.
- Redis.
- Structured logging.
- OpenAPI documentation.
- Pytest.
- Ruff.
- Mypy where practical.

### Reporting

- Server-side PDF generation.
- Private storage abstraction.
- Protected download endpoint.

Exact versions and selected packages will be recorded during repository foundation setup.

---

## Safe Transport Gateway

All target-facing network requests must pass through a centralized Safe Transport Gateway.

Scanner detectors and HTTP target-verification modules must not create direct target-facing network clients.

The gateway will enforce:

- Supported schemes.
- URL normalization.
- Hostname validation.
- Controlled DNS resolution.
- IPv4 and IPv6 address checks.
- Private and loopback blocking.
- Link-local and reserved blocking.
- Cloud metadata blocking.
- Port restrictions.
- Scan-scope restrictions.
- Manual redirect validation.
- Timeouts.
- Response-size limits.
- Request budgets.
- Cancellation.
- Safe error handling.

---

## Finding Classification

### Severity

```text
critical
high
medium
low
informational
```

### Confidence

```text
high
medium
low
```

### Validation Status

```text
confirmed
likely
potential
informational
passed
inconclusive
error
```

The scanner must not represent uncertain evidence as a confirmed vulnerability.

---

## Repository Documentation

The planning baseline is defined by:

```text
PROJECT_CHARTER.md
docs/REQUIREMENTS.md
docs/SECURITY_MODEL.md
docs/ARCHITECTURE.md
docs/DATABASE_SCHEMA.md
docs/API_SPEC.md
docs/TEST_STRATEGY.md
docs/EXTERNAL_SERVICES.md
docs/IMPLEMENTATION_PLAN.md
AGENTS.md
```

Read these files before implementing application features.

---

## Planned Repository Structure

```text
authorized-web-security-scanner/
├── PROJECT_CHARTER.md
├── README.md
├── AGENTS.md
├── .gitignore
├── .env.example
├── docker-compose.yml
├── Makefile
│
├── docs/
│   ├── REQUIREMENTS.md
│   ├── SECURITY_MODEL.md
│   ├── ARCHITECTURE.md
│   ├── DATABASE_SCHEMA.md
│   ├── API_SPEC.md
│   ├── TEST_STRATEGY.md
│   ├── EXTERNAL_SERVICES.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── design/
│   └── decisions/
│
├── backend/
├── frontend/
├── scripts/
└── .github/
    └── workflows/
```

Some directories do not exist yet because implementation has not started.

---

## Development Status

### Completed

- Project charter.
- Software requirements.
- Security model.
- System architecture.
- Database schema.
- REST API specification.
- Test strategy.
- External-service evaluation framework.
- Implementation plan.
- Coding-agent instructions.
- Repository secret-exclusion baseline.
- Environment-variable template.

### Foundation Created

- Django backend skeleton.
- React and Vite frontend shell.
- PostgreSQL and Redis Docker Compose services.
- Celery initialization.
- Health endpoints.
- Common API, error, request-ID, logging, pagination, permission, and service interfaces.
- Backend and frontend test tooling.
- Initial GitHub Actions workflow.
- Authentication and account lifecycle APIs with hashed one-time tokens and revocable refresh sessions.
- Minimum frontend authentication pages and protected-route foundation.

### Not Yet Implemented

- Domain model migrations beyond the minimal custom-user foundation.
- Target verification.
- Safe Transport Gateway.
- Scanner engine.
- Celery workers.
- Findings.
- Reports.
- Deployment.

---

## Local Development

The planned local services are:

```text
PostgreSQL
Redis
Django API
Celery worker
React development server
```

The repository will later support a workflow similar to:

```bash
cp .env.example .env
docker compose up -d postgres redis
```

Backend setup:

```bash
cd backend
uv sync --all-groups
uv run python manage.py check
uv run pytest
```

Frontend setup:

```bash
cd frontend
npm install
npm run dev
```

Do not use the placeholder environment configuration in production.

---

## Environment Variables

Real secrets must never be committed.

Use:

```text
.env.example
```

as a variable-name template.

Use an ignored local file such as:

```text
.env
```

for development values.

Production secrets belong in the deployment provider's environment or secret-management system.

Never commit:

- Django secret keys.
- Database credentials.
- Redis credentials.
- API keys.
- Private keys.
- Access tokens.
- Refresh tokens.
- Storage credentials.

---

## Testing Strategy

The planned test layers include:

- Static analysis.
- Unit tests.
- Database tests.
- API tests.
- Authorization tests.
- Scanner transport tests.
- SSRF regression tests.
- Worker tests.
- Frontend component tests.
- Accessibility tests.
- End-to-end tests.
- Deployment validation.

Automated scanner tests must use controlled fixtures and must not scan arbitrary public systems.

---

## Development Workflow

Every implementation task should:

1. Read `AGENTS.md`.
2. Read relevant planning documents.
3. Inspect existing code.
4. Make a focused change.
5. Add tests.
6. Run verification commands.
7. Review the Git diff.
8. Report exact results.
9. Create a focused commit.

Generated code is not considered complete until it is tested.

---

## External Services

No hosting, email, database, Redis, storage, or monitoring provider has been approved for production yet.

Candidate providers must be reviewed for:

- Official documentation.
- Security.
- Privacy.
- Data shared.
- Rate limits.
- Free-tier limits.
- Pricing risk.
- Failure behavior.
- Vendor lock-in.
- Replacement strategy.

The first version does not require an AI-provider API key.

---

## AI Coding Agents

Codex, ChatGPT, Claude, and similar tools may assist with:

- Planning.
- Documentation.
- Code generation.
- Tests.
- Review.
- Refactoring.

They are not runtime dependencies.

AI-generated code still requires:

- Diff review.
- Executed tests.
- Security review.
- Clear commits.

Production secrets and private user data must not be provided to coding agents.

---

## Initial Implementation Order

The implementation begins with:

```text
Phase 1 — Repository Foundation
```

The first coding phase will create:

- Django foundation.
- React foundation.
- PostgreSQL and Redis local configuration.
- Celery initialization.
- Health checks.
- Testing tools.
- Continuous integration.

Scanner detectors will not be implemented in the first phase.

Phase 2 — Backend Core and Common Infrastructure adds reusable API contracts,
request correlation, safe diagnostics, pagination, permissions, configuration
validation, transaction helpers, and test factories. It does not implement
authentication or scanner workflows.

---

## Disclaimer

A scanner result does not prove that a target is completely secure.

A clean result does not replace:

- Manual security review.
- Professional penetration testing.
- Secure development practices.
- Dependency management.
- Infrastructure hardening.
- Ongoing monitoring.

The scanner reports only the checks that it was configured and authorized to perform.

---

## License

A project license has not yet been selected.

Do not assume reuse, redistribution, or commercial-use permissions until a license file is added.
