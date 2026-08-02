# Authorized Web Security Scanner

## Implementation Plan

**Document Version:** 0.1  
**Project Status:** Planning Complete — Implementation Pending  
**Project Owner:** X  
**Repository:** `authorized-web-security-scanner`

**Related Documents:**

- `PROJECT_CHARTER.md`
- `docs/REQUIREMENTS.md`
- `docs/SECURITY_MODEL.md`
- `docs/ARCHITECTURE.md`
- `docs/DATABASE_SCHEMA.md`
- `docs/API_SPEC.md`
- `docs/TEST_STRATEGY.md`
- `docs/EXTERNAL_SERVICES.md`

---

# 1. Purpose

This document defines the implementation sequence for the Authorized Web Security Scanner.

It converts the approved project documents into small, testable development phases.

For every phase, this document defines:

- The objective.
- Dependencies.
- Files and modules involved.
- Functional requirements.
- Security requirements.
- Tests and verification commands.
- Acceptance criteria.
- Commit checkpoint.
- Conditions that block progression.

The project must not be generated as one large unreviewed implementation.

Each phase must be completed, tested, reviewed, and committed before the next dependent phase begins.

---

# 2. Delivery Principles

The project will follow these principles:

1. Build incrementally.
2. Review existing files before making changes.
3. Do not rewrite correct work without a clear reason.
4. Separate planning, implementation, testing, and deployment.
5. Build security controls before active scanning.
6. Use the backend as the final authority for authorization.
7. Keep long-running work outside API request processes.
8. Centralize all target-facing network access.
9. Add automated tests with each feature.
10. Do not commit secrets.
11. Do not claim tests pass unless commands were executed successfully.
12. Review the Git diff before every commit.
13. Record known limitations honestly.
14. Prefer provider-independent internal interfaces.
15. Keep the first release focused.
16. Avoid adding optional features before P0 requirements are complete.
17. Preserve data ownership and authorization boundaries.
18. Use controlled fixtures instead of arbitrary public scan targets.
19. Keep active scanning disabled by default.
20. Update documentation when implementation decisions change.

---

# 3. Source of Truth

The following documents define the current approved project behavior:

```text
PROJECT_CHARTER.md
docs/REQUIREMENTS.md
docs/SECURITY_MODEL.md
docs/ARCHITECTURE.md
docs/DATABASE_SCHEMA.md
docs/API_SPEC.md
docs/TEST_STRATEGY.md
docs/EXTERNAL_SERVICES.md
```

When implementation conflicts with these documents:

1. Stop the affected work.
2. Identify the conflict.
3. Propose a documented resolution.
4. Update the relevant planning document or create an Architecture Decision Record.
5. Continue only after the decision is recorded.

Code must not silently redefine the approved product.

---

# 4. Repository Strategy

The target repository structure is:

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
├── tests/
└── .github/
    └── workflows/
```

Directories will be created only when their implementation phase begins.

---

# 5. Branch and Commit Strategy

The default branch is:

```text
main
```

Development should normally use focused branches such as:

```text
phase/01-repository-foundation
feature/authentication
feature/target-verification
security/safe-http-client
fix/scan-cancellation
```

Each commit should:

- Represent one coherent change.
- Include related tests.
- Avoid unrelated formatting changes.
- Avoid secrets.
- Use a descriptive message.
- Leave the repository in a reviewable state.

Example commit format:

```text
Add target URL normalization service
```

Optional body:

```text
Implement scheme, hostname, port, and embedded-credential validation.
Add unit tests for supported and rejected URL forms.
```

---

# 6. Phase Completion Rules

A phase is complete only when:

- Its required files exist.
- Its acceptance criteria are satisfied.
- Required tests pass.
- Linting and type checks pass where configured.
- The application starts where applicable.
- The Git diff is reviewed.
- No real secret is present.
- Known limitations are documented.
- The phase has a clean commit.
- Dependent documentation is updated.

Generated code without verification is not considered complete.

---

# 7. Global Security Gates

The following capabilities must remain disabled until their gates pass.

## 7.1 Active Scanning

Active scanning remains disabled until:

- Authentication is implemented.
- Object ownership is enforced.
- Target verification is implemented.
- Scope enforcement is implemented.
- The Safe Transport Gateway is implemented.
- SSRF tests pass.
- Rate limits are implemented.
- Audit logging is implemented.
- Cancellation is implemented.
- Worker idempotency is implemented.
- Emergency scanning controls exist.
- Every active detector receives explicit safety approval.

---

## 7.2 Production Deployment

Production deployment is blocked until:

- `DEBUG=False` is verified.
- Production secrets are configured outside Git.
- HTTPS is configured.
- Allowed hosts are restricted.
- CORS and CSRF origins are restricted.
- PostgreSQL and Redis use approved access controls.
- Report storage is private.
- Required tests pass.
- Django deployment checks pass.
- Backup and recovery procedures are documented.
- Monitoring and incident controls are available.

---

# 8. Phase 0 — Documentation Baseline

## Objective

Establish a complete planning and governance baseline before application code is created.

## Required Files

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
README.md
.gitignore
.env.example
```

## Tasks

- Confirm all documents use consistent terminology.
- Confirm scan states are consistent.
- Confirm severity, confidence, and validation values are consistent.
- Confirm the API and database schema match.
- Confirm active scanning remains disabled.
- Confirm no service is falsely described as approved.
- Confirm no real API keys or credentials are present.

## Acceptance Criteria

- All baseline files exist.
- No application source code has been generated prematurely.
- The repository is private.
- Documentation is internally consistent.
- Secrets are absent.

## Commit

```text
Complete project planning baseline
```

---

# 9. Phase 1 — Repository Foundation

## Objective

Create a clean, reproducible development foundation without implementing product features.

## Dependencies

- Phase 0 complete.

## Deliverables

```text
backend/
frontend/
scripts/
.github/workflows/
docker-compose.yml
Makefile
```

## Backend Foundation

Create:

- Python project configuration.
- Django project skeleton.
- Environment-based settings.
- Health application.
- PostgreSQL connection configuration.
- Redis connection configuration.
- Celery initialization.
- Basic structured logging.
- Testing configuration.
- Formatting and linting configuration.

Do not create scanner detectors in this phase.

## Frontend Foundation

Create:

- React.
- TypeScript.
- Vite.
- Tailwind CSS.
- React Router.
- TanStack Query.
- Testing framework.
- Basic application shell.
- Environment configuration.

Do not implement full pages in this phase.

## Local Infrastructure

`docker-compose.yml` should initially provide:

- PostgreSQL.
- Redis.

The API and frontend may run directly on the developer machine initially.

## CI Foundation

Create initial checks for:

- Python formatting.
- Python linting.
- Django checks.
- Backend tests.
- Frontend formatting.
- Frontend linting.
- TypeScript checking.
- Frontend tests.
- Frontend production build.
- Secret scanning.

## Acceptance Criteria

- PostgreSQL starts locally.
- Redis starts locally.
- Django starts.
- React development server starts.
- Backend health endpoint responds.
- Frontend renders the initial shell.
- Backend tests run.
- Frontend tests run.
- No secrets are committed.
- `.env.example` documents required variables.

## Verification Commands

Proposed commands:

```bash
docker compose up -d postgres redis
cd backend
python manage.py check
pytest

cd ../frontend
npm run lint
npm run typecheck
npm run test
npm run build
```

## Commit

```text
Create repository development foundation
```

---

# 10. Phase 2 — Backend Core and Common Infrastructure

## Objective

Create reusable backend infrastructure before domain features.

## Dependencies

- Phase 1 complete.

## Modules

```text
backend/common/
backend/apps/health/
backend/config/
```

## Deliverables

- Standard API response helpers.
- Standard error structure.
- Request-ID middleware.
- Structured logging.
- Safe exception handling.
- Pagination.
- Base permissions.
- Rate-limit interface.
- Audit-service interface.
- UUID conventions.
- Shared timestamp conventions.
- Test factories.
- Database transaction helpers.

## Security Requirements

- Error responses must not expose stack traces.
- Logs must not contain secrets.
- Request IDs must be safe.
- Authentication-independent public health responses must reveal minimal information.
- CORS must not use unrestricted production defaults.

## Tests

- Request-ID generation.
- Error-response structure.
- Safe error redaction.
- Pagination.
- Health endpoints.
- Configuration loading.
- Missing required environment variable behavior.

## Acceptance Criteria

- Standard errors match `docs/API_SPEC.md`.
- Health checks function safely.
- Logging is structured.
- Test environment is isolated.
- Common infrastructure has automated tests.

## Commit

```text
Add backend core infrastructure
```

---

# 11. Phase 3 — Custom User Model and Authentication

## Objective

Implement secure account and authentication workflows.

## Dependencies

- Phase 2 complete.
- Custom user model must exist before normal migrations expand.

## Backend Deliverables

```text
backend/apps/accounts/
```

Implement:

- Custom user model.
- Account status.
- Role field.
- Registration.
- Email-verification token records.
- Login.
- Short-lived access credentials.
- Refresh sessions.
- Secure refresh cookie.
- CSRF protection.
- Credential rotation.
- Logout.
- Logout all sessions.
- Password reset.
- Password change.
- Account suspension handling.
- Authentication audit events.

## Frontend Deliverables

Implement:

- Registration page.
- Login page.
- Email-verification state.
- Password-reset pages.
- Session refresh behavior.
- Logout.
- Protected route foundation.

## Security Requirements

- Passwords use an approved Django hasher.
- Raw reset and verification tokens are not stored.
- Long-lived credentials are not stored in browser local storage.
- Registration cannot set role or status.
- Login errors are generic.
- Authentication endpoints are rate limited.
- Cookie-authenticated operations use CSRF protection.

## Tests

- Registration.
- Duplicate email.
- Duplicate username.
- Weak password.
- Role mass assignment.
- Login.
- Generic login errors.
- Refresh rotation.
- Refresh reuse.
- Logout.
- Revocation.
- Password reset.
- Suspended account.
- CSRF enforcement.

## Acceptance Criteria

- User can register, verify, log in, refresh, and log out.
- Suspended users cannot refresh sessions.
- Cross-account session access is impossible.
- Authentication audit events are recorded.
- Tests pass.

## Commit

```text
Implement secure authentication lifecycle
```

---

# 12. Phase 4 — Audit Logging and Platform Controls

## Objective

Implement security accountability and emergency controls before scan functionality.

## Dependencies

- Phase 3 complete.

## Deliverables

```text
backend/apps/audit/
backend/apps/platform_controls/
```

Implement:

- Audit model.
- Central audit service.
- Stable action identifiers.
- Safe metadata.
- Administrator audit API.
- Global scan enable/disable state.
- Active-scan enable/disable state.
- Administrative state-change audit events.

## Security Requirements

- Audit records are append-only at application level.
- Standard users cannot read system-wide audit logs.
- Secrets are removed from metadata.
- Emergency controls require administrator permission.
- Administrative changes are audited.

## Tests

- Audit creation.
- Secret redaction.
- Append-only behavior.
- Standard-user denial.
- Administrator access.
- Global scan-disable behavior.
- Active scan remains disabled by default.

## Acceptance Criteria

- Sensitive actions can be audited.
- Emergency scan creation can be disabled.
- Active scanning is globally disabled.
- Tests pass.

## Commit

```text
Add audit logging and platform safety controls
```

---

# 13. Phase 5 — Target Management

## Objective

Allow authenticated users to manage safe stored target records.

## Dependencies

- Phase 4 complete.

## Backend Deliverables

```text
backend/apps/targets/
```

Implement:

- Target model.
- Target create/list/detail/update.
- URL parsing.
- URL normalization.
- Scheme validation.
- Hostname validation.
- Port validation.
- Embedded-credential rejection.
- Ownership filtering.
- Soft deletion.
- Disable and enable actions.
- Target audit events.

Creating a target must not perform a scan.

## Frontend Deliverables

Implement:

- Target list.
- Add target form.
- Target detail.
- Disable confirmation.
- Delete confirmation.
- Empty states.
- Loading and error states.

## Security Requirements

- Every target is user owned.
- Users cannot retrieve other users' targets.
- Hostname changes do not silently preserve authorization.
- Unsupported schemes are rejected.
- Arbitrary ports are rejected.
- URLs containing credentials are rejected.

## Tests

- Valid target.
- Invalid URL.
- Unsupported scheme.
- Embedded credentials.
- Invalid port.
- Duplicate target.
- Cross-user access.
- Disable.
- Soft delete.
- Blocked state.

## Acceptance Criteria

- Users can manage only their own targets.
- New targets begin in `pending_verification`.
- No scan request is issued during target creation.
- Tests pass.

## Commit

```text
Implement secure target management
```

---

# 14. Phase 6 — Safe Transport Gateway

## Objective

Create the mandatory centralized outbound network layer.

## Dependencies

- Phase 5 complete.
- Must be completed before HTTP target verification or scanner detectors.

## Deliverables

```text
backend/scanner/transport/
backend/scanner/policies/
backend/scanner/redaction/
```

Implement:

- Safe URL normalization.
- Supported-scheme checks.
- Controlled DNS resolution.
- IPv4 classification.
- IPv6 classification.
- Private-address rejection.
- Loopback rejection.
- Link-local rejection.
- Reserved-address rejection.
- Metadata-destination rejection.
- Port allowlist.
- Manual redirect processing.
- Redirect destination validation.
- Scope enforcement hooks.
- Connection timeout.
- Read timeout.
- Total timeout.
- Maximum response bytes.
- Maximum decompressed bytes.
- Approved outbound headers.
- Scanner-specific user agent.
- Safe normalized exceptions.
- Cancellation hooks.
- Request-budget hooks.

## Architecture Rule

No scanner detector or HTTP target-verification implementation may:

- Import and use `requests` directly.
- Import and use `httpx` directly.
- Import and use `aiohttp` directly.
- Use `urllib.request` directly.
- Create raw target-facing sockets.
- Follow redirects automatically.

All target-facing network requests must use the Safe Transport Gateway.

## Tests

Implement the complete SSRF regression suite defined in:

```text
docs/TEST_STRATEGY.md
```

## Acceptance Criteria

- Unsafe addresses are rejected.
- Redirects are validated individually.
- Mixed safe and unsafe DNS answers are handled safely.
- Response limits work.
- Timeouts work.
- Direct detector network access is structurally prohibited.
- SSRF test suite passes.

## Commit

```text
Implement centralized safe outbound transport
```

---

# 15. Phase 7 — Target Verification

## Objective

Verify control over targets before active scanning.

## Dependencies

- Phase 6 complete.

## Deliverables

```text
backend/apps/verifications/
```

Implement initially:

- Secure token generation.
- Token-digest storage.
- Expiration.
- Attempt limits.
- DNS TXT verification.
- Hosted-file verification.
- HTML meta verification.
- Verification status.
- Verification revocation.
- Verification expiration.
- Safe asynchronous verification where required.
- Audit events.

## Frontend Deliverables

Implement:

- Verification-method selection.
- DNS instructions.
- File instructions.
- HTML meta instructions.
- One-time token notice.
- Pending/checking/success/failure/expired states.
- Revoke action.

## Security Requirements

- Raw tokens are shown only when created.
- Raw tokens are never logged.
- HTTP verification uses the Safe Transport Gateway.
- DNS results are validated.
- Verification is bound to one user and target.
- Verification does not automatically authorize unrelated subdomains or ports.

## Tests

- Token security.
- Token expiration.
- Attempt limits.
- DNS verification.
- HTTP file verification.
- Meta verification.
- Cross-user access.
- Revocation.
- Expiration.
- Unsafe HTTP verification destination.

## Acceptance Criteria

- At least one verification method works end to end.
- All three methods have approved designs or implementation.
- Verification bypass tests pass.
- Active scanning remains disabled.
- Tests pass.

## Commit

```text
Implement authorized target verification
```

---

# 16. Phase 8 — Scan Scope and Scan Profiles

## Objective

Define exactly what a scan may access and which checks it may run.

## Dependencies

- Phase 7 complete.

## Deliverables

```text
backend/apps/scan_profiles/
backend/apps/targets/scopes/
```

Implement:

- Versioned scan scopes.
- Exact hostname rules.
- Optional approved subdomain rules.
- Included paths.
- Excluded paths.
- Approved ports.
- Request budgets.
- Time budgets.
- Concurrency budgets.
- Redirect budgets.
- Response-size budgets.
- Scope activation.
- Scope archive.
- Versioned detector records.
- Versioned scan profiles.
- Passive profile seed data.
- Active profile records disabled by default.

## Frontend Deliverables

Implement:

- Scope creation.
- Scope-version history.
- Scope activation.
- Passive-profile list.
- Clear display of limits.
- Warning before scope expansion.

## Security Requirements

- Only one active scope per target.
- Scope expansion must be explicit.
- Existing scans retain immutable snapshots.
- Active profiles cannot be enabled.
- User values cannot exceed platform limits.

## Tests

- Scope matching.
- Excluded paths.
- Port restrictions.
- Subdomain rules.
- Versioning.
- Activation transaction.
- Cross-user access.
- Profile visibility.
- Disabled active profile.

## Acceptance Criteria

- A user can create and activate a safe scope.
- Passive profiles are available.
- Active profiles remain unavailable.
- Tests pass.

## Commit

```text
Add versioned scan scopes and profiles
```

---

# 17. Phase 9 — Scan Orchestration and Celery

## Objective

Create asynchronous scan lifecycle management without full detector implementation.

## Dependencies

- Phase 8 complete.

## Deliverables

```text
backend/apps/scans/
backend/config/celery.py
```

Implement:

- Scan model.
- Immutable target snapshot.
- Immutable scope snapshot.
- Immutable profile snapshot.
- Authorization snapshot.
- Scan state machine.
- Scan creation API.
- Idempotency.
- Celery task submission.
- Queue failure handling.
- Worker task claiming.
- Row locking.
- Task identity.
- Heartbeats.
- Cancellation state.
- Stale task detection.
- Retry policy.
- Terminal-state protection.
- Scan events.
- Polling endpoint.

## Security Requirements

- Worker reloads current database state.
- Queue message contains identifiers only.
- Worker rechecks user, target, and platform status.
- Duplicate tasks are safe.
- Cancelled scans stop new work.
- Queue failure does not return false success.

## Tests

- Scan creation.
- Idempotency.
- Queue success.
- Queue failure.
- Duplicate delivery.
- State transitions.
- Cancellation.
- Worker restart simulation.
- Stale task.
- Cross-user access.

## Acceptance Criteria

- A controlled placeholder task can move through the lifecycle.
- Duplicate task delivery does not duplicate completion.
- Cancellation works.
- Polling returns safe progress.
- Tests pass.

## Commit

```text
Implement asynchronous scan orchestration
```

---

# 18. Phase 10 — Passive Scanner Engine

## Objective

Implement the first safe scanner capabilities.

## Dependencies

- Phase 9 complete.
- Safe Transport Gateway tests passing.

## Initial Passive Detectors

Implement reviewed detectors for:

- HTTP security headers.
- HTTPS behavior.
- TLS certificate metadata.
- Cookie security attributes.
- Redirect behavior.
- Safe server-metadata exposure.
- Carefully reviewed public-resource analysis.

## Detector Requirements

Every detector must define:

- Detector key.
- Version.
- Scan type.
- Maximum requests.
- Maximum duration.
- Allowed methods.
- Finding categories.
- Failure behavior.

## Security Requirements

Passive detectors must not:

- Submit forms.
- Upload files.
- Authenticate into the target.
- Change target data.
- Perform unrestricted crawling.
- Use destructive payloads.
- Bypass the Safe Transport Gateway.

## Finding Accuracy Rules

Detectors must not classify:

- A login page as broken access control merely because it returns `200`.
- `robots.txt` as a vulnerability merely because it exists.
- A timeout as a vulnerability.
- Reflected text as confirmed script execution.
- A server banner as confirmed exploitability.
- A missing header as automatically critical.

## Tests

- Successful detector results.
- Missing data.
- Malformed data.
- Timeout.
- Transport rejection.
- Inconclusive result.
- Safe evidence.
- Budget compliance.
- False-positive regression cases.

## Acceptance Criteria

- Passive scan executes through Celery.
- Every target request uses the Safe Transport Gateway.
- Findings use canonical classification.
- Non-fatal detector failures do not corrupt the scan.
- Tests pass.

## Commit

```text
Implement controlled passive scanner engine
```

---

# 19. Phase 11 — Findings and Evidence

## Objective

Store, display, review, and protect scan findings.

## Dependencies

- Phase 10 complete.

## Backend Deliverables

```text
backend/apps/findings/
```

Implement:

- Finding records.
- Severity.
- Confidence.
- Validation status.
- Fingerprints.
- Deduplication.
- Structured evidence.
- Redaction.
- Content hashes.
- Finding review states.
- Finding APIs.
- Evidence APIs.
- Finding statistics.

## Frontend Deliverables

Implement:

- Finding list.
- Filters.
- Severity and confidence display.
- Validation-status display.
- Finding details.
- Sanitized evidence display.
- Review actions.
- Empty and error states.

## Security Requirements

- Evidence is sanitized before storage.
- Raw credentials are prohibited.
- User reviews do not overwrite scanner output.
- Cross-user access is denied.
- Hostile text is rendered safely.

## Tests

- Deduplication.
- Redaction.
- Evidence limits.
- Cross-user access.
- Finding review.
- Safe frontend rendering.
- Canonical classification.

## Acceptance Criteria

- Users can review only findings belonging to their scans.
- Secrets do not appear in evidence.
- Finding statistics are correct.
- Tests pass.

## Commit

```text
Add findings, evidence, and review workflows
```

---

# 20. Phase 12 — Frontend Application Workflows

## Objective

Complete the main user interface for the passive-scanning release.

## Dependencies

- Backend APIs for authentication, targets, verification, scopes, scans, and findings.

## Design Preparation

Before implementing final screens, create:

```text
docs/design/DESIGN_SYSTEM.md
docs/design/USER_FLOWS.md
docs/design/COMPONENT_INVENTORY.md
docs/design/ACCESSIBILITY_GUIDE.md
```

The design process must:

- Review existing product requirements.
- Avoid filler content.
- Use a consistent visual system.
- Use accessible contrast.
- Avoid color-only status communication.
- Support keyboard interaction.
- Support mobile, tablet, and desktop.
- Maintain readable security data.
- Avoid misleading security claims.

## Main Screens

Implement:

- Application shell.
- Dashboard.
- Target list.
- Add target.
- Target detail.
- Verification.
- Scope management.
- Profile selection.
- Scan confirmation.
- Scan progress.
- Scan events.
- Findings list.
- Finding detail.
- Account settings.
- Error and empty states.

## Tests

- Component tests.
- Feature tests.
- API mocks.
- Responsive tests.
- Accessibility tests.
- Protected routes.
- Token refresh.
- Progress polling.
- Safe hostile-text rendering.

## Acceptance Criteria

- Main passive workflow can be completed through the UI.
- Critical actions work using keyboard navigation.
- Mobile layout is usable.
- No status depends on color alone.
- Tests and production build pass.

## Commit

```text
Implement complete passive-scanning interface
```

---

# 21. Phase 13 — PDF Reports and Private Storage

## Objective

Generate professional, secure, versioned PDF reports.

## Dependencies

- Findings complete.
- Report storage abstraction selected.

## Deliverables

```text
backend/apps/reports/
backend/infrastructure/storage/
```

Implement:

- Report model.
- Versioning.
- Report task.
- Report storage interface.
- Local development storage.
- Private production adapter.
- PDF generator.
- Executive summary.
- Scope summary.
- Finding statistics.
- Detailed findings.
- Remediation.
- Limitations.
- Authorization notice.
- Checksums.
- Authorized download.
- Report deletion.
- Report audit events.

## Security Requirements

- Untrusted text is escaped.
- External resources are not automatically loaded.
- Reports do not include secrets.
- Storage is private.
- Storage keys are not exposed.
- Downloads enforce ownership.
- Temporary worker files are deleted safely.

## Tests

- Report generation.
- Empty findings.
- Many findings.
- Unicode.
- Hostile markup.
- Storage failure.
- Cross-user denial.
- Checksum.
- Versioning.
- Safe filename.
- Audit event.

## Acceptance Criteria

- A completed passive scan can generate a report.
- Owner can download the report.
- Another user cannot access it.
- Storage is private.
- Tests pass.

## Commit

```text
Implement secure versioned PDF reports
```

---

# 22. Phase 14 — Dashboard, Administration, and Observability

## Objective

Complete operational visibility and administrative safeguards.

## Dependencies

- Core passive-scanning workflow complete.

## Deliverables

Implement:

- User dashboard summary.
- Recent scans.
- Finding trends.
- Administrator user list.
- User suspension.
- Target blocking.
- Audit-log viewer.
- Safe system status.
- Queue health summary.
- Worker health summary.
- Error metrics.
- Emergency scan controls.
- Structured logging integration.
- Optional monitoring adapter.

## Security Requirements

- Dashboard data is user scoped.
- Administrator access is explicit.
- Administrative actions are audited.
- System status does not expose secrets.
- Monitoring failure does not break the application.

## Tests

- Dashboard ownership.
- Administrator permissions.
- Suspension.
- Target blocking.
- Global scan disable.
- Safe system status.
- Audit events.

## Acceptance Criteria

- Administrators can respond to abuse or incidents.
- Users see only their data.
- Emergency controls work.
- Tests pass.

## Commit

```text
Add dashboard, administration, and observability
```

---

# 23. Phase 15 — End-to-End and Security Hardening

## Objective

Verify the complete passive-scanning release.

## Dependencies

- Phases 1 through 14 complete.

## Required Work

- End-to-end passive workflow.
- Cross-user isolation workflow.
- Cancellation workflow.
- Report workflow.
- SSRF regression suite.
- Secret scanning.
- Dependency audit.
- Accessibility review.
- Responsive review.
- Performance baseline.
- Migration verification.
- Backup restore test.
- Production configuration review.
- Documentation review.

## Required Commands

Final commands will be defined by the repository, but must include equivalents of:

```bash
make verify
python manage.py check --deploy
npm run build
npm run test:e2e
```

## Acceptance Criteria

- All required release gates pass.
- No unresolved critical defect.
- No unresolved high security defect.
- Documentation matches implementation.
- Known limitations are documented.
- Active scanning remains disabled.

## Commit

```text
Complete passive release security hardening
```

---

# 24. Phase 16 — Deployment

## Objective

Deploy the approved passive-scanning release.

## Dependencies

- Phase 15 complete.
- External providers reviewed and approved.

## Deployment Units

- Frontend.
- Django API.
- Celery scanner worker.
- Celery report worker when separated.
- PostgreSQL.
- Redis.
- Private report storage.

## Deployment Tasks

- Configure production environment variables.
- Run migrations.
- Configure HTTPS.
- Configure allowed hosts.
- Configure CORS.
- Configure CSRF.
- Configure secure cookies.
- Configure private storage.
- Configure worker limits.
- Configure health checks.
- Configure error monitoring.
- Configure backups.
- Verify rollback process.
- Verify emergency scan-disable control.

## Acceptance Criteria

- Production health checks pass.
- Core user flow works using a controlled target.
- Reports remain private.
- Secrets remain outside Git.
- Monitoring is active.
- Backup procedure is verified.
- Active scanning remains disabled.

## Commit

```text
Document and verify production deployment
```

---

# 25. Phase 17 — Authorized Active Scanning

## Objective

Introduce limited active checks only after the passive release is secure.

## Dependencies

- All prior phases complete.
- Active-scanning security gates approved.
- Legal and terms workflow reviewed.
- Every detector approved individually.

## Rules

Active detectors must:

- Use verified targets.
- Use explicit authorization.
- Use immutable scope.
- Use bounded requests.
- Use bounded concurrency.
- Use safe non-destructive tests.
- Stop on policy violation.
- Produce full audit records.
- Remain individually disableable.

Active detectors must not provide:

- Password attacks.
- Credential stuffing.
- Denial-of-service tests.
- Destructive command execution.
- File deletion.
- Data modification.
- Malware upload.
- Persistence.
- Evasion.
- Stealth behavior.
- Unrestricted crawling.

## Acceptance Criteria

- Detector safety review complete.
- Detector tests pass.
- Authorization workflow passes.
- Scope enforcement passes.
- Request budgets pass.
- Emergency disable works.
- Active profile is enabled only after explicit approval.

## Commit

```text
Add first approved active scanner profile
```

---

# 26. Phase Task Template for Codex

Use this format for every Codex task:

```markdown
# Task

## Objective

State one specific outcome.

## Read First

List the exact documents and source files that must be reviewed.

## Allowed Changes

List files or directories that may be modified.

## Prohibited Changes

List files or behaviors that must not be changed.

## Functional Requirements

State the required behavior.

## Security Requirements

State mandatory security controls.

## Tests Required

List exact test cases.

## Commands Required

List commands that must be executed.

## Acceptance Criteria

Define measurable completion conditions.

## Final Report

Report:

- Files changed
- Dependencies added
- Commands executed
- Test results
- Security considerations
- Known limitations
- Suggested next task
```

---

# 27. Codex Execution Rules

For every task, Codex must:

1. Read `AGENTS.md`.
2. Read the documents relevant to the task.
3. Inspect existing code.
4. State assumptions.
5. Make only the requested changes.
6. Add or update tests.
7. Run required commands.
8. Review the diff.
9. Report exact results.
10. Avoid claiming unexecuted tests passed.

Codex must not:

- Build the entire project from one request.
- Add dependencies without justification.
- Commit secrets.
- Enable active scanning early.
- Add destructive payloads.
- Bypass the Safe Transport Gateway.
- Rewrite unrelated files.
- Replace working architecture without approval.
- Invent service credentials.
- Invent successful command output.

---

# 28. Dependency Management

Before adding a dependency, record:

- Purpose.
- Runtime or development classification.
- Official source.
- License.
- Maintenance status.
- Security concerns.
- Alternatives.
- Why existing functionality is insufficient.
- Tests that cover its use.

Lockfiles must be committed.

Examples:

```text
package-lock.json
poetry.lock
uv.lock
requirements lock file
```

The final Python dependency manager will be selected during Phase 1.

---

# 29. Documentation Maintenance

Update documents when implementation changes:

- Architecture changes require an ADR.
- API changes require `docs/API_SPEC.md`.
- Database changes require `docs/DATABASE_SCHEMA.md`.
- Security changes require `docs/SECURITY_MODEL.md`.
- External provider changes require `docs/EXTERNAL_SERVICES.md`.
- Test changes require `docs/TEST_STRATEGY.md`.
- Environment variable changes require `.env.example`.
- Setup changes require `README.md`.

Documentation must not describe features that do not exist without marking them as planned.

---

# 30. Architecture Decision Records

Create records under:

```text
docs/decisions/
```

Initial expected ADRs:

```text
0001-modular-monolith.md
0002-authentication-strategy.md
0003-safe-transport-gateway.md
0004-background-task-processing.md
0005-report-storage.md
0006-polling-for-scan-progress.md
```

Each ADR should contain:

- Status.
- Context.
- Decision.
- Alternatives.
- Security impact.
- Consequences.
- Migration considerations.

---

# 31. Definition of Done

A feature is done only when:

- Requirement is implemented.
- Security controls are implemented.
- Unit tests pass.
- Integration tests pass where required.
- Authorization tests pass.
- Documentation is updated.
- Error states are handled.
- Logging is safe.
- No secret is committed.
- Accessibility is considered for UI work.
- Diff is reviewed.
- Known limitations are recorded.
- Commit is created.

---

# 32. Initial Release Definition

The first complete release includes:

- Secure account management.
- User-owned targets.
- Target verification.
- Versioned scan scope.
- Passive scan profiles.
- Asynchronous execution.
- Safe Transport Gateway.
- Findings and evidence.
- Finding review.
- PDF reports.
- Dashboard.
- Audit logging.
- Administrative safety controls.
- Automated tests.
- Production deployment documentation.

The first release does not require active scanning.

---

# 33. Accepted Implementation Decisions

1. Implementation is incremental.
2. Documentation is completed before feature coding.
3. The modular monolith is implemented before considering services.
4. Authentication precedes scan functionality.
5. Audit and emergency controls precede scan functionality.
6. The Safe Transport Gateway precedes target-facing HTTP verification.
7. Target verification precedes active scanning.
8. Passive scanning precedes active scanning.
9. PostgreSQL is the permanent source of truth.
10. Redis is used for short-lived coordination and Celery.
11. Worker tasks use identifiers rather than sensitive payloads.
12. React code is organized by feature.
13. Backend code is organized by domain.
14. Polling is used for the first scan-progress implementation.
15. Reports use private storage.
16. All phases include tests.
17. AI coding agents are development tools only.
18. Test claims require actual command output.
19. External services require review.
20. Active scanning remains disabled until all release gates pass.

---

# 34. Pending Implementation Decisions

The following remain pending until their phases:

1. Exact Python dependency manager.
2. Exact Python and Django versions.
3. Exact authentication package.
4. Exact HTTP client used inside the Safe Transport Gateway.
5. Exact DNS resolver implementation.
6. Exact Celery lock implementation.
7. Exact PDF library.
8. Exact report-storage provider.
9. Exact email provider.
10. Exact hosting providers.
11. Exact monitoring provider.
12. Exact rate limits.
13. Exact scan limits.
14. Exact data-retention periods.
15. Exact coverage thresholds.
16. Exact browser support matrix.
17. Exact active detector list.

---

# 35. Acceptance Criteria

This implementation plan is accepted when:

- Implementation phases are defined.
- Dependencies are defined.
- Security gates are defined.
- Phase deliverables are defined.
- Phase tests are defined.
- Acceptance criteria are defined.
- Commit checkpoints are defined.
- Codex task boundaries are defined.
- Definition of done is defined.
- Deployment sequence is defined.
- Active scanning is correctly delayed.
- Accepted and pending decisions are recorded.

---

# 36. Next Step

After all baseline files are committed, begin:

```text
Phase 1 — Repository Foundation
```

Do not begin with scanner detectors or active vulnerability checks.
