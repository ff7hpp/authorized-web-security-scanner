# Authorized Web Security Scanner

## Test Strategy

**Document Version:** 0.1  
**Project Status:** Planning  
**Project Owner:** X  
**Repository:** `authorized-web-security-scanner`

**Related Documents:**

- `PROJECT_CHARTER.md`
- `docs/REQUIREMENTS.md`
- `docs/SECURITY_MODEL.md`
- `docs/ARCHITECTURE.md`
- `docs/DATABASE_SCHEMA.md`
- `docs/API_SPEC.md`

---

# 1. Purpose

This document defines the testing strategy for the Authorized Web Security Scanner.

It specifies:

- Testing principles.
- Test levels.
- Test environments.
- Test ownership.
- Backend tests.
- Frontend tests.
- API tests.
- Database tests.
- Scanner tests.
- Safe Transport Gateway tests.
- SSRF regression tests.
- Worker and queue tests.
- Report tests.
- Security tests.
- End-to-end tests.
- Continuous integration.
- Test-data rules.
- Coverage expectations.
- Release gates.
- Defect handling.
- Test evidence requirements.

The objective is not only to confirm that the application works.

The objective is also to confirm that the application fails safely, enforces authorization, protects internal networks, preserves data isolation, and does not misrepresent uncertain security findings.

---

# 2. Testing Objectives

The test strategy must verify that the platform:

1. Implements the approved functional requirements.
2. Enforces authentication and authorization.
3. Prevents cross-user data access.
4. Prevents unauthorized active scanning.
5. Blocks unsafe outbound destinations.
6. Enforces scan scope.
7. Handles redirects safely.
8. Handles DNS and network failures safely.
9. Enforces request, time, response-size, and concurrency limits.
10. Processes scans asynchronously.
11. Handles duplicate worker delivery.
12. Handles cancellation safely.
13. Stores findings consistently.
14. Sanitizes evidence.
15. Protects reports.
16. Avoids exposing secrets in logs or errors.
17. Remains usable on supported screen sizes.
18. Handles partial failure without corrupting data.
19. Produces repeatable and reviewable test evidence.
20. Prevents unsafe scanner features from being enabled prematurely.

---

# 3. Testing Principles

The project will follow these testing principles:

1. Security controls must be tested, not assumed.
2. Tests must be automated where practical.
3. Tests must be deterministic.
4. Tests must not scan arbitrary public systems.
5. Tests must use controlled fixtures.
6. Scanner network behavior must be mockable.
7. Tests must include negative cases.
8. Authorization tests must include cross-user attempts.
9. State transitions must be tested.
10. Duplicate task delivery must be tested.
11. Failure paths must receive the same attention as success paths.
12. Test data must not contain real secrets.
13. Production credentials must never be used in testing.
14. Every fixed security defect should receive a regression test.
15. Active scanning must remain disabled until all required security gates pass.
16. Test results must be reproducible in local development and CI.
17. Tests must verify behavior rather than implementation details whenever practical.
18. Test suites must remain independent from third-party service availability.
19. External integrations must use mocks, fakes, or dedicated sandbox environments.
20. A generated file or passing build alone does not prove the feature is correct.

---

# 4. Test Levels

The project will use the following test levels:

```text
Static Analysis
Unit Tests
Component Tests
Integration Tests
API Contract Tests
Security Regression Tests
End-to-End Tests
Deployment Validation
Manual Exploratory Testing
```

Each level serves a different purpose.

---

# 5. Test Pyramid

The project should prefer:

```text
Many unit tests
A moderate number of integration tests
A focused number of end-to-end tests
```

Recommended direction:

- Unit tests should cover domain rules and pure logic.
- Integration tests should cover module and infrastructure boundaries.
- End-to-end tests should cover only critical user journeys.
- Manual testing should focus on usability, accessibility, visual quality, and unusual behavior.

The project must not rely primarily on slow end-to-end tests.

---

# 6. Test Environments

The project will support separate test environments.

## 6.1 Local Development

Purpose:

- Fast developer feedback.
- Unit tests.
- Integration tests.
- Controlled scanner fixtures.
- Frontend development tests.
- Manual debugging.

Local services may include:

- PostgreSQL.
- Redis.
- Django API.
- Celery worker.
- React frontend.
- Controlled local target service.

---

## 6.2 Automated Test Environment

Purpose:

- Continuous integration.
- Isolated database testing.
- Redis-backed worker testing.
- Frontend tests.
- API integration tests.
- Security regression tests.

The automated environment must:

- Use temporary credentials.
- Use a temporary database.
- Reset state between test runs.
- Avoid production services.
- Avoid public internet scanning.
- Produce machine-readable test reports.

---

## 6.3 Staging Environment

Purpose:

- Deployment verification.
- End-to-end testing.
- Production-like configuration testing.
- Monitoring verification.
- Report storage testing.
- Worker deployment testing.

Staging must use:

- Separate database.
- Separate Redis.
- Separate report storage.
- Separate secrets.
- Controlled testing targets.

Staging must not use production user data.

---

## 6.4 Production Validation

Production validation must be limited to:

- Health checks.
- Deployment checks.
- Configuration checks.
- Safe smoke tests.
- Monitoring confirmation.
- Migration confirmation.

Production validation must not perform uncontrolled active scans.

---

# 7. Test Data Policy

## 7.1 Approved Test Data

Tests may use:

- Generated users.
- Generated targets.
- Reserved example domains.
- Controlled local HTTP services.
- Mock HTTP responses.
- Synthetic findings.
- Synthetic reports.
- Fake authentication tokens.
- Fake API keys.
- Sanitized configuration.

---

## 7.2 Prohibited Test Data

Tests must not use:

- Real user passwords.
- Real access tokens.
- Real refresh tokens.
- Real API keys.
- Production database credentials.
- Real private keys.
- Unapproved public targets.
- Personal user records.
- Production reports.
- Production scan findings.

---

## 7.3 Reserved Domains

Documentation and test examples should prefer reserved domains such as:

```text
example.com
example.org
example.net
```

Automated tests must not assume those domains are available for live scanning.

Network behavior should normally be mocked or routed to controlled fixtures.

---

# 8. Test Fixtures

The project will define reusable fixtures for:

- Anonymous visitor.
- Pending user.
- Active standard user.
- Suspended user.
- Administrator.
- Verified target.
- Unverified target.
- Expired verification.
- Disabled target.
- Blocked target.
- Active scan scope.
- Archived scan scope.
- Passive scan profile.
- Disabled scan profile.
- Active scan profile.
- Queued scan.
- Running scan.
- Completed scan.
- Failed scan.
- Cancelled scan.
- Finding.
- Finding evidence.
- Generated report.
- Audit event.

Fixtures must remain minimal and understandable.

---

# 9. Backend Test Stack

The proposed backend test stack is:

```text
pytest
pytest-django
pytest-cov
factory_boy
freezegun or equivalent
responses, respx, or equivalent HTTP mocking
```

Final package selection will occur during repository setup.

Django's built-in test framework may still be used where appropriate.

---

# 10. Frontend Test Stack

The proposed frontend test stack is:

```text
Vitest
Testing Library
Mock Service Worker
Playwright
axe-core or equivalent accessibility testing
```

Final packages and versions will be selected during repository setup.

---

# 11. Static Analysis

Static analysis should run before or alongside automated tests.

---

## 11.1 Python Static Checks

Planned checks:

```text
Ruff formatting
Ruff linting
Mypy where practical
Django system checks
Django deployment checks
```

Example commands:

```bash
ruff format --check .
ruff check .
mypy .
python manage.py check
```

Before production deployment:

```bash
python manage.py check --deploy
```

---

## 11.2 Frontend Static Checks

Planned checks:

```text
Prettier formatting
ESLint
TypeScript type checking
Production build
```

Example commands:

```bash
npm run format:check
npm run lint
npm run typecheck
npm run build
```

---

## 11.3 Secret Scanning

The repository must run secret scanning.

The test pipeline should reject likely committed:

- API keys.
- Private keys.
- Database credentials.
- Access tokens.
- Cloud credentials.
- Real `.env` files.

Placeholder values in `.env.example` must remain clearly fake.

---

## 11.4 Dependency Scanning

The project should check dependencies for known vulnerabilities.

Checks may include:

- Python dependency audit.
- npm dependency audit.
- GitHub dependency review.
- Automated dependency alerts.

A dependency warning must be reviewed rather than ignored automatically.

---

# 12. Unit Testing

Unit tests should focus on isolated logic without requiring the full application stack.

---

## 12.1 Account Unit Tests

Test:

- Username normalization.
- Email normalization.
- Account-state rules.
- Password validation integration.
- Terms acceptance requirements.
- Session eligibility.
- Suspension behavior.
- Deletion eligibility.
- Role assignment restrictions.

---

## 12.2 Target Unit Tests

Test:

- URL normalization.
- Scheme validation.
- Hostname normalization.
- Port validation.
- Embedded-credential rejection.
- Fragment removal.
- Duplicate target behavior.
- Target state transitions.
- Verification expiration.
- Soft deletion.

---

## 12.3 Scope Unit Tests

Test:

- Path normalization.
- Included-path matching.
- Excluded-path matching.
- Hostname matching.
- Subdomain restrictions.
- Port restrictions.
- Request-budget validation.
- Duration validation.
- Concurrency validation.
- Redirect-limit validation.
- One active scope rule.

---

## 12.4 Scan State Unit Tests

Test approved transitions:

```text
queued → validating
validating → running
running → cancelling
running → completed
running → completed_with_warnings
running → failed
cancelling → cancelled
queued → cancelled
queued → expired
```

Test prohibited transitions:

```text
completed → running
failed → running
cancelled → running
expired → queued
```

Terminal states must remain terminal.

---

## 12.5 Finding Unit Tests

Test:

- Severity values.
- Confidence values.
- Validation status values.
- Review status values.
- Fingerprint generation.
- Deduplication.
- Evidence redaction.
- Evidence size limits.
- User review behavior.
- Original detector result preservation.

---

## 12.6 Report Unit Tests

Test:

- Report version generation.
- Filename generation.
- Checksum calculation.
- Report status transitions.
- Safe text escaping.
- Private storage-key handling.
- Report eligibility.
- Partial-report labeling.
- Storage failure behavior.

---

## 12.7 Audit Unit Tests

Test:

- Stable action names.
- Actor classification.
- Outcome classification.
- Safe metadata filtering.
- Secret redaction.
- Append-only behavior.
- Resource-reference handling.
- Deleted-user behavior.

---

# 13. Database Tests

Database tests must verify both application behavior and database constraints.

---

## 13.1 User Constraints

Test:

- Case-insensitive email uniqueness.
- Case-insensitive username uniqueness.
- Approved role values.
- Approved account states.
- Anonymized account restrictions.
- Session cascade behavior.
- Audit `SET NULL` behavior.

---

## 13.2 Target Constraints

Test:

- Owner relationship.
- Active target uniqueness per normalized URL.
- Approved schemes.
- Valid port range.
- Verified status requiring timestamp.
- Soft-deleted target exclusion.
- Blocked target scan prevention.

---

## 13.3 Scope Constraints

Test:

- Version uniqueness.
- One active scope per target.
- Positive request limits.
- Positive time limits.
- Valid concurrency.
- Valid redirect limits.
- Protection of scopes referenced by scans.

---

## 13.4 Profile and Detector Constraints

Test:

- Detector key and version uniqueness.
- Profile slug and version uniqueness.
- Profile-detector uniqueness.
- Execution-order uniqueness.
- Active detector safety-approval requirement.
- Active profile verification requirement.
- Protected deletion behavior.

---

## 13.5 Scan Constraints

Test:

- Valid scan status.
- Progress range.
- Non-negative counts.
- Unique task ID.
- Snapshot presence.
- Terminal-state protection.
- Immutable snapshots.
- Protected foreign keys.
- Optimistic lock behavior.

---

## 13.6 Finding Constraints

Test:

- Canonical values.
- Unique scan fingerprint.
- Review-field consistency.
- Evidence relationship.
- Cascade behavior during approved scan purge.

---

## 13.7 Report Constraints

Test:

- Version uniqueness.
- Completed-report required fields.
- Report ownership consistency.
- Non-negative download count.
- Controlled deletion behavior.

---

# 14. API Tests

API tests must validate the public contract documented in `docs/API_SPEC.md`.

---

## 14.1 API Response Structure

Test:

- Single-resource response format.
- Collection response format.
- Pagination format.
- Error format.
- Request identifier presence.
- Safe timestamps.
- UUID serialization.
- Unknown-field handling.

---

## 14.2 Authentication API Tests

Test:

- Registration success.
- Duplicate email rejection.
- Duplicate username rejection.
- Weak password rejection.
- Terms acceptance requirement.
- User-controlled role rejection.
- Generic login failure.
- Successful login.
- Access-token expiration.
- Refresh success.
- Refresh rotation.
- Refresh reuse handling.
- Refresh revocation.
- Logout.
- Logout all sessions.
- Password reset request.
- Generic reset response.
- Single-use reset token.
- Expired reset token.
- Suspended-account behavior.
- Disabled-account behavior.
- CSRF enforcement.

---

## 14.3 Current User API Tests

Test:

- Read current profile.
- Update allowed fields.
- Reject role modification.
- Reject status modification.
- Change password.
- Reject incorrect current password.
- Revoke other sessions.
- Request account deletion.
- Reject deletion without confirmation.

---

## 14.4 Target API Tests

Test:

- List only owned targets.
- Create valid target.
- Reject unsupported scheme.
- Reject embedded credentials.
- Reject invalid hostname.
- Reject invalid port.
- Reject duplicate active target.
- Read owned target.
- Deny cross-user target access.
- Update allowed fields.
- Reject direct hostname expansion.
- Disable target.
- Enable eligible target.
- Soft-delete target.
- Prevent scan after deletion.

---

## 14.5 Verification API Tests

Test:

- Create DNS verification.
- Create file verification.
- Create meta verification.
- Return raw verification value once.
- Hide raw token in subsequent reads.
- Enforce token expiration.
- Enforce attempt limit.
- Deny cross-user verification access.
- Check verification asynchronously.
- Revoke verification.
- Expire target verification.
- Prevent active scans after revocation.

---

## 14.6 Scope API Tests

Test:

- Create valid scope.
- Reject mismatched hostname.
- Reject unauthorized subdomains.
- Reject invalid paths.
- Reject unsupported ports.
- Reject excessive limits.
- List scope versions.
- Activate new scope.
- Deactivate previous scope transactionally.
- Archive inactive scope.
- Reject archiving the only active scope.
- Deny cross-user scope access.

---

## 14.7 Scan Profile API Tests

Test:

- List active profiles.
- Hide disabled profiles from standard users.
- Filter by scan type.
- Retrieve profile details.
- Avoid exposing unsafe internal payload details.
- Hide active profiles before release gates pass.

---

## 14.8 Scan API Tests

Test:

- Create passive scan.
- Require idempotency key.
- Return original result for repeated identical request.
- Reject reused key with different payload.
- Reject arbitrary URL field.
- Reject unowned target.
- Reject unowned scope.
- Reject target-scope mismatch.
- Reject unavailable profile.
- Reject active scan on unverified target.
- Require active confirmation.
- Enforce user quota.
- Enforce target concurrency.
- Enforce global disable state.
- Return `202 Accepted`.
- Retrieve owned scan.
- Deny cross-user scan access.
- Cancel eligible scan.
- Reject cancellation of terminal scan.
- Retry by creating a new scan.
- Never overwrite the original scan.

---

## 14.9 Finding API Tests

Test:

- List findings for owned scan.
- Filter by severity.
- Filter by confidence.
- Filter by validation status.
- Retrieve finding.
- Deny cross-user finding access.
- Retrieve sanitized evidence.
- Update review status.
- Preserve original detector fields.
- Reject unsupported review status.

---

## 14.10 Report API Tests

Test:

- Generate report from eligible scan.
- Require idempotency key.
- Reject running scan.
- Retrieve report status.
- Deny cross-user report access.
- Download authorized report.
- Reject expired report.
- Hide storage key.
- Hide internal file path.
- Set safe download headers.
- Delete report.
- Record report audit events.

---

## 14.11 Administrative API Tests

Test:

- Deny standard users.
- List users as administrator.
- Suspend user.
- Revoke sessions after suspension.
- Reactivate user.
- Block target.
- Prevent blocked target execution.
- Unblock target with re-verification requirement.
- Read audit logs.
- Disable scan creation.
- Enable scan creation.
- Read safe system status.
- Audit every administrative state change.

---

# 15. Authorization Tests

Authorization tests are mandatory for every protected resource.

Use at least two standard users:

```text
user_a
user_b
```

For each user-owned resource, test that `user_b` cannot:

- List `user_a` resources.
- Retrieve `user_a` resources.
- Update `user_a` resources.
- Delete `user_a` resources.
- Start actions against `user_a` resources.
- Download `user_a` reports.

Resources include:

- Targets.
- Verifications.
- Scopes.
- Scans.
- Scan events.
- Findings.
- Evidence.
- Reports.

Authorization must be tested at both list and detail endpoints.

---

# 16. Safe Transport Gateway Tests

All target-facing HTTP requests must use the Safe Transport Gateway.

Tests must confirm that scanner detectors and HTTP verification methods cannot bypass it.

---

## 16.1 URL Parsing Tests

Test:

- Valid HTTPS URL.
- Valid approved HTTP URL.
- Missing hostname.
- Unsupported scheme.
- Embedded username.
- Embedded password.
- Invalid port.
- Control characters.
- Excessive URL length.
- Invalid Unicode hostname.
- Internationalized domain normalization.
- Trailing-dot hostname behavior.
- Fragment removal.
- Encoded delimiter handling.

---

## 16.2 Address Classification Tests

Test rejection of:

- IPv4 loopback.
- IPv6 loopback.
- IPv4 private addresses.
- IPv6 private addresses.
- IPv4 link-local addresses.
- IPv6 link-local addresses.
- Multicast addresses.
- Reserved addresses.
- Unspecified addresses.
- Broadcast addresses.
- Configured internal ranges.
- Cloud metadata destinations.

Test acceptance only for controlled safe public-address fixtures.

---

## 16.3 DNS Resolution Tests

Test:

- Single safe address.
- Multiple safe addresses.
- One safe and one unsafe address.
- Only unsafe addresses.
- Resolution failure.
- Empty response.
- Excessive DNS answers.
- IPv4 and IPv6 combination.
- Changed DNS response.
- DNS timeout.
- Rebinding simulation.

A hostname with an unsafe relevant answer must be rejected according to the approved policy.

---

## 16.4 Redirect Tests

Test:

- Same-host redirect.
- In-scope path redirect.
- Redirect outside allowed path.
- Redirect to different hostname.
- Redirect to private address.
- Redirect to metadata address.
- HTTPS-to-HTTP downgrade.
- Relative redirect.
- Redirect loop.
- Excessive redirect count.
- Invalid `Location` header.
- Redirect with embedded credentials.
- Redirect to unsupported scheme.

Automatic redirect following must remain disabled.

---

## 16.5 Port Tests

Test:

- HTTPS port 443.
- Approved HTTP port 80.
- Explicit approved development port.
- Unsupported port.
- Port zero.
- Port greater than 65535.
- Port hidden through URL encoding.
- Port changed during redirect.

---

## 16.6 Timeout Tests

Test:

- Connection timeout.
- Read timeout.
- Total operation timeout.
- Detector timeout.
- Scan total timeout.
- Timeout during redirect.
- Timeout during streamed response.

Timeouts must produce safe normalized errors.

---

## 16.7 Response Size Tests

Test:

- Small response.
- Response at exact maximum size.
- Response exceeding maximum size.
- Chunked response exceeding maximum size.
- Compressed response.
- Decompressed response exceeding limit.
- Missing content length.
- Incorrect content length.
- Infinite stream simulation.

The gateway must stop reading after the approved limit.

---

## 16.8 Header Tests

Test that outbound requests do not forward:

- Platform authorization headers.
- User cookies.
- Refresh credentials.
- Internal service headers.
- Infrastructure metadata.
- Browser session headers.

Test use of an approved scanner-specific `User-Agent`.

---

## 16.9 Scope Enforcement Tests

Test:

- Exact hostname allowed.
- Unauthorized subdomain rejected.
- Approved subdomain accepted when enabled.
- Included path accepted.
- Excluded path rejected.
- Path traversal normalization.
- Encoded path normalization.
- Redirect leaving scope rejected.
- Port outside scope rejected.
- Request budget exhaustion.

---

# 17. SSRF Security Regression Suite

The SSRF suite is a mandatory release gate.

It must cover, at minimum:

```text
127.0.0.1
::1
private IPv4 ranges
private IPv6 ranges
link-local ranges
reserved ranges
metadata destinations
encoded IP representations
mixed DNS answers
DNS rebinding simulations
redirects to unsafe destinations
unsupported schemes
unsupported ports
embedded credentials
oversized responses
slow responses
redirect loops
```

Tests must use controlled fixtures and mocks.

The suite must not contact real internal infrastructure.

---

# 18. Scanner Engine Tests

---

## 18.1 Orchestrator Tests

Test:

- Load queued scan.
- Recheck current account state.
- Recheck target state.
- Recheck verification.
- Load immutable snapshots.
- Select approved detectors.
- Enforce detector order.
- Enforce request budget.
- Enforce time budget.
- Update progress.
- Check cancellation.
- Continue after non-fatal detector error.
- Stop after fatal policy violation.
- Finalize counts.
- Produce terminal state.

---

## 18.2 Detector Interface Tests

Every detector must define:

- Detector key.
- Version.
- Scan type.
- Maximum requests.
- Maximum duration.
- Allowed methods.
- Failure behavior.

Tests must reject detectors missing required declarations.

---

## 18.3 Direct Network Access Prevention

Architecture tests should detect forbidden imports or direct use of network clients inside detector modules.

Examples of prohibited direct detector dependencies may include:

```text
requests
httpx
urllib.request
socket
aiohttp
```

This check does not prohibit approved infrastructure modules from using a reviewed HTTP library.

It prevents detectors from bypassing the centralized gateway.

---

## 18.4 Passive Detector Tests

Each passive detector should test:

- Expected successful response.
- Missing data.
- Malformed data.
- Timeout.
- Transport denial.
- Inconclusive result.
- Error result.
- Evidence sanitation.
- Severity assignment.
- Confidence assignment.
- Validation status assignment.
- Request-budget compliance.

---

## 18.5 Finding Accuracy Tests

Test that detectors do not incorrectly classify:

- A normal login page as broken access control.
- Presence of `robots.txt` as a vulnerability by itself.
- A missing header as automatically critical.
- Reflected text as confirmed script execution.
- A server banner as confirmed exploitability.
- A timeout as a security finding.
- A transport error as a vulnerability.

Uncertain evidence must use an appropriate confidence and validation status.

---

# 19. Worker and Celery Tests

---

## 19.1 Task Submission Tests

Test:

- Scan record committed before submission.
- Queue success.
- Queue failure.
- Correct failure state after submission failure.
- Task payload contains identifiers only.
- Task payload excludes secrets.

---

## 19.2 Task Claiming Tests

Test:

- Valid queued task.
- Duplicate delivery.
- Existing lock.
- Terminal scan.
- Cancelled scan.
- Disabled target.
- Suspended user.
- Revoked verification.
- Mismatched task ID.
- Stale task.

---

## 19.3 Idempotency Tests

Duplicate task execution must not create:

- Duplicate findings.
- Duplicate scan events.
- Duplicate reports.
- Duplicate final audit entries.
- Invalid state transitions.

---

## 19.4 Retry Tests

Test temporary retry behavior for:

- Temporary database connection failure.
- Temporary Redis failure.
- Temporary target connection failure where approved.

Test no automatic retry for:

- Authorization failure.
- Scope violation.
- Blocked destination.
- User cancellation.
- Unsupported port.
- Invalid target.
- Verification failure.

---

## 19.5 Timeout Tests

Test:

- Soft time limit.
- Hard time limit.
- Detector timeout.
- Transport timeout.
- Report timeout.
- Graceful cleanup.
- Final safe status.

---

## 19.6 Cancellation Tests

Test cancellation while:

- Queued.
- Validating.
- Between detectors.
- Reading a response.
- Waiting after temporary failure.
- Generating a report.

Cancellation must:

- Prevent new work.
- Preserve completed safe results.
- Store cancellation timestamps.
- Avoid showing full completion.
- Produce an audit event.

---

## 19.7 Worker Restart Tests

Test:

- Worker stops before scan starts.
- Worker stops during detector execution.
- Worker stops during finding storage.
- Worker stops during finalization.
- Task is redelivered.
- Idempotency prevents corruption.
- Stale-running scan is detected.

---

# 20. Scan Event Tests

Test:

- Monotonic sequence numbers.
- Event ordering.
- Safe level values.
- Message length limits.
- Metadata size limits.
- Secret redaction.
- Polling after a sequence number.
- No duplicate sequence numbers.
- User ownership enforcement.
- Hidden debug details for standard users.

---

# 21. Finding and Evidence Tests

Test:

- Canonical severity.
- Canonical confidence.
- Canonical validation status.
- Canonical review status.
- Finding fingerprint stability.
- Per-scan deduplication.
- Separate findings across different scans.
- Evidence content hash.
- Evidence deduplication.
- Evidence redaction.
- Evidence size limits.
- Safe response excerpts.
- No authorization headers.
- No full cookie values.
- No API keys.
- No passwords.
- No raw verification tokens.

---

# 22. Report Tests

---

## 22.1 Report Generation Tests

Test:

- Completed scan.
- Completed-with-warnings scan.
- Approved partial cancelled scan.
- Ineligible running scan.
- Empty findings.
- Many findings.
- Long descriptions.
- Unicode text.
- Hostile markup.
- Control characters.
- Missing evidence.
- Storage upload success.
- Storage upload failure.
- Database finalization failure.

---

## 22.2 PDF Safety Tests

Test that untrusted content:

- Is escaped.
- Does not execute scripts.
- Does not load external resources.
- Does not alter file paths.
- Does not inject additional report sections.
- Does not expose internal storage locations.
- Does not break report generation.

---

## 22.3 Report Authorization Tests

Test:

- Owner download.
- Cross-user download rejection.
- Administrator-authorized download.
- Expired report rejection.
- Deleted report rejection.
- Missing storage object.
- Invalid checksum.
- Safe download filename.
- Private cache headers.
- Audit event on download.

---

## 22.4 Report Version Tests

Test:

- First report version.
- Regenerated report version.
- Version uniqueness.
- Immutable previous report.
- Updated finding review state.
- Correct report snapshot.
- Concurrent generation requests.
- Idempotency key behavior.

---

# 23. Logging and Redaction Tests

Tests must verify that the following never appear in logs:

- Passwords.
- Access tokens.
- Refresh tokens.
- Authorization headers.
- Full cookies.
- Verification tokens.
- API keys.
- Database URLs.
- Redis URLs.
- Private keys.
- Storage credentials.
- Full target response bodies.

---

## 23.1 Error Logging Tests

Test:

- API exception.
- Validation error.
- Database failure.
- Redis failure.
- Worker failure.
- Report failure.
- Target timeout.
- SSRF block.

Logs may include safe diagnostic codes and identifiers.

Logs must not expose secret values.

---

## 23.2 Log Injection Tests

Test values containing:

- Newlines.
- Tabs.
- Control characters.
- Fake log prefixes.
- JSON-breaking text.
- Excessive-length strings.

Structured logging must preserve record boundaries.

---

# 24. Frontend Component Tests

Test reusable frontend components including:

- Buttons.
- Inputs.
- Select controls.
- Dialogs.
- Alerts.
- Tables.
- Status badges.
- Progress indicators.
- Pagination.
- Empty states.
- Error states.
- Confirmation screens.

Tests should prefer accessible roles and labels rather than internal CSS selectors.

---

# 25. Frontend Feature Tests

---

## 25.1 Authentication Interface

Test:

- Registration form.
- Password validation.
- Terms checkbox.
- Login form.
- Generic authentication error.
- Token-refresh behavior.
- Logout.
- Password reset.
- Suspended-account state.

---

## 25.2 Target Interface

Test:

- Empty target list.
- Add target form.
- URL validation feedback.
- Target details.
- Verification status.
- Disable confirmation.
- Delete confirmation.
- Cross-user resources never appearing.

---

## 25.3 Verification Interface

Test:

- Method selection.
- DNS instructions.
- File instructions.
- Meta-tag instructions.
- One-time token visibility notice.
- Pending state.
- Checking state.
- Verified state.
- Failed state.
- Expired state.
- Retry behavior.
- Revocation confirmation.

---

## 25.4 Scope Interface

Test:

- Create scope.
- Validate hostname.
- Validate paths.
- Validate ports.
- Display platform maximums.
- Activate scope.
- Show archived versions.
- Prevent silent authorization expansion.

---

## 25.5 Scan Interface

Test:

- Profile selection.
- Passive scan confirmation.
- Active scan authorization confirmation.
- Start scan.
- Duplicate-click protection.
- Queued state.
- Running state.
- Progress polling.
- Warning state.
- Failure state.
- Cancellation.
- Terminal state.
- Retry action.

---

## 25.6 Finding Interface

Test:

- Severity display.
- Confidence display.
- Validation-status display.
- Filtering.
- Ordering.
- Finding details.
- Evidence display.
- False-positive review.
- Remediated review.
- Risk-accepted review.
- Safe rendering of hostile text.

---

## 25.7 Report Interface

Test:

- Generate report.
- Queued state.
- Generating state.
- Completed state.
- Failed state.
- Download.
- Delete confirmation.
- Version history.

---

# 26. Frontend API Mocking

Frontend component and feature tests should use controlled API mocks.

Mock Service Worker or an equivalent tool may simulate:

- Successful requests.
- Validation errors.
- Authentication expiration.
- Permission denial.
- Rate limiting.
- Server errors.
- Slow responses.
- Network failure.
- Scan progress changes.

Mocks must follow the documented API contract.

---

# 27. Accessibility Testing

Accessibility testing must include automated and manual checks.

---

## 27.1 Automated Accessibility Checks

Test:

- Missing form labels.
- Invalid ARIA use.
- Low contrast where detectable.
- Missing button names.
- Dialog accessibility.
- Landmark structure.
- Heading order.
- Keyboard-focus visibility.

---

## 27.2 Manual Accessibility Checks

Verify:

- Keyboard-only navigation.
- Logical focus order.
- Focus trapping in dialogs.
- Focus restoration after dialog closure.
- Screen-reader status announcements.
- Scan progress announcements.
- Error association with fields.
- No color-only severity communication.
- Sufficient target sizes.
- Mobile usability.
- Reduced-motion behavior where applicable.

---

# 28. Responsive Testing

The frontend must be tested at representative sizes.

Suggested viewports:

```text
Mobile: 375 × 667
Large mobile: 430 × 932
Tablet: 768 × 1024
Laptop: 1366 × 768
Desktop: 1920 × 1080
```

Test:

- Navigation.
- Forms.
- Tables.
- Finding cards.
- Scan progress.
- Report actions.
- Dialogs.
- Long URLs.
- Long error messages.
- No unintended horizontal scrolling.

---

# 29. End-to-End Tests

End-to-end tests should cover a controlled complete workflow.

---

## 29.1 Primary Passive Scan Journey

1. Register a user.
2. Verify email using a controlled fixture.
3. Log in.
4. Create a target.
5. Create target verification.
6. Complete verification using a controlled target.
7. Create a scope.
8. Activate the scope.
9. Select a passive profile.
10. Start the scan.
11. Poll scan progress.
12. Review scan events.
13. Review findings.
14. Update finding review status.
15. Generate a report.
16. Download the report.
17. Log out.

---

## 29.2 Unauthorized Access Journey

1. Create `user_a`.
2. Create `user_b`.
3. Create resources for `user_a`.
4. Attempt access as `user_b`.
5. Confirm list isolation.
6. Confirm detail denial.
7. Confirm update denial.
8. Confirm report download denial.
9. Confirm no sensitive existence leakage.

---

## 29.3 Cancellation Journey

1. Create an eligible scan.
2. Start controlled long-running fixture.
3. Request cancellation.
4. Confirm status becomes `cancelling`.
5. Confirm worker stops new operations.
6. Confirm terminal status becomes `cancelled`.
7. Confirm completed safe results remain.
8. Confirm report is labeled partial when allowed.

---

## 29.4 Active Scan Release-Gate Journey

Before release gates pass:

1. Verify a target.
2. Select active profile.
3. Attempt scan creation.
4. Confirm rejection because active scanning is disabled.

After release gates pass:

1. Verify target.
2. Review scope.
3. Provide explicit authorization confirmations.
4. Start only approved controlled active checks.
5. Confirm audit record.
6. Confirm request-budget enforcement.
7. Confirm no scope escape.

---

# 30. Manual Exploratory Testing

Manual exploratory testing should examine:

- Confusing user flows.
- Unexpected navigation.
- Long data values.
- Empty accounts.
- Many targets.
- Many findings.
- Slow scan progress.
- Partial failures.
- Session expiration during work.
- Browser refresh during scan.
- Multiple browser tabs.
- Mobile interaction.
- Accessibility behavior.
- Visual consistency.
- Misleading security wording.

Exploratory findings should be recorded as issues.

---

# 31. Performance Testing

Initial performance testing should focus on realistic limits rather than internet-scale load.

---

## 31.1 API Performance

Measure:

- Authentication response time.
- Target-list response time.
- Scan-list response time.
- Finding-list response time.
- Dashboard-summary response time.
- Report-status response time.

Tests must use realistic pagination.

---

## 31.2 Database Performance

Review:

- User target queries.
- Recent scan queries.
- Running scan queries.
- Finding filters.
- Audit log filters.
- Stale worker queries.

Use:

```text
EXPLAIN
EXPLAIN ANALYZE
```

with safe non-production data.

---

## 31.3 Worker Performance

Measure:

- Queue waiting time.
- Scan execution duration.
- Detector duration.
- Report-generation duration.
- Retry behavior.
- Cancellation response.
- Worker memory usage.
- Worker concurrency.

---

## 31.4 Resource Exhaustion Tests

Controlled tests should verify protection against:

- Excessive scan creation.
- Excessive report generation.
- Large target responses.
- Slow target responses.
- Redirect loops.
- Excessive findings.
- Queue flooding.
- High concurrency.

Tests must remain within controlled environments.

---

# 32. Reliability Tests

Test system behavior when:

- PostgreSQL is temporarily unavailable.
- Redis is temporarily unavailable.
- Worker is unavailable.
- Report storage is unavailable.
- Email provider is unavailable.
- Monitoring provider is unavailable.
- Target DNS fails.
- Target TLS fails.
- Target response is malformed.
- Queue submission partially fails.
- Database transaction rolls back.

The system must not falsely report success.

---

# 33. Migration Tests

Database migrations must be tested from:

- Empty database.
- Previous supported schema.
- Staging-like dataset where practical.

Test:

- Migration success.
- Constraint creation.
- Default values.
- Data migration.
- Migration rollback or recovery notes.
- Application startup after migration.
- No secret output in migration logs.

---

# 34. Backup and Recovery Tests

Before production release, verify:

- Database backup creation.
- Database restore into isolated environment.
- Report-storage recovery procedure.
- Secret rotation procedure.
- Worker recovery.
- Audit-log preservation.

Recovery testing must not overwrite production.

---

# 35. Continuous Integration

Continuous integration should run on:

- Pull requests.
- Pushes to protected branches.
- Release candidates.
- Scheduled security checks where appropriate.

---

## 35.1 Backend CI Jobs

Planned jobs:

```text
Python formatting
Python linting
Python type checking
Django checks
Database migrations
Backend unit tests
Backend integration tests
API tests
SSRF regression tests
Coverage report
```

---

## 35.2 Frontend CI Jobs

Planned jobs:

```text
Frontend formatting
Frontend linting
TypeScript checking
Frontend unit tests
Frontend accessibility checks
Frontend production build
```

---

## 35.3 Security CI Jobs

Planned jobs:

```text
Secret scanning
Dependency review
Python dependency audit
npm dependency audit
Forbidden detector import check
Security regression suite
```

---

## 35.4 End-to-End CI

End-to-end tests may run:

- On protected pull requests.
- On the main branch.
- Before deployment.
- In staging after deployment.

They should not unnecessarily delay every small local change.

---

# 36. Test Commands

Final commands will be confirmed during repository setup.

Proposed backend commands:

```bash
pytest
pytest --cov
ruff format --check .
ruff check .
mypy .
python manage.py check
```

Proposed frontend commands:

```bash
npm run test
npm run lint
npm run typecheck
npm run build
npm run test:e2e
```

Proposed complete verification command:

```bash
make verify
```

or:

```bash
./scripts/verify.sh
```

The exact command will be created during repository foundation setup.

---

# 37. Coverage Expectations

Coverage percentage is not the only quality measure.

Initial direction:

- Critical domain-policy modules should have very high coverage.
- Authorization logic should have complete positive and negative cases.
- Safe Transport Gateway should have comprehensive branch coverage.
- Scan state transitions should have complete transition coverage.
- General backend coverage should not fall below the agreed threshold.
- Frontend critical workflows should have focused coverage.
- End-to-end tests should cover critical journeys, not every UI variation.

A high number must not hide weak security testing.

---

# 38. Mandatory Security Test Areas

The following areas are release-blocking:

```text
Authentication lifecycle
Object-level authorization
Target ownership
Target verification
Scope enforcement
Safe Transport Gateway
SSRF prevention
Redirect validation
Response-size limits
Scan cancellation
Worker idempotency
Secret redaction
Report authorization
Administrative permissions
```

Failure in any mandatory security suite blocks release.

---

# 39. Defect Severity

Defects should be classified as:

## Critical

Examples:

- Cross-user report access.
- Scanner reaches internal infrastructure.
- Authentication bypass.
- Active scan runs without authorization.
- Secret exposed publicly.
- Administrator privilege escalation.

Release is blocked.

---

## High

Examples:

- Target scope bypass.
- Refresh credential reuse not detected.
- Report storage becomes public.
- Worker duplicates destructive state.
- Security log contains credentials.

Release is normally blocked.

---

## Medium

Examples:

- Incorrect finding severity.
- Important workflow error.
- Incomplete cancellation state.
- Missing audit event.
- Significant accessibility failure.

Must be triaged before release.

---

## Low

Examples:

- Minor visual inconsistency.
- Non-critical wording issue.
- Small usability defect.
- Non-blocking test-maintenance issue.

May be scheduled later with approval.

---

# 40. Regression Testing

Every corrected security defect must include:

1. A test reproducing the original failure.
2. A code fix.
3. A passing regression test.
4. A review of related code paths.
5. Documentation update when requirements changed.

A defect must not be closed only because manual testing no longer reproduces it.

---

# 41. Test Evidence

Test evidence should include:

- Command executed.
- Environment.
- Commit identifier.
- Test result.
- Failure output when applicable.
- Coverage result.
- Relevant screenshots only when useful.
- Known skipped tests.
- Reason for every skipped test.

Generated test reports may be stored as CI artifacts.

Secrets must not appear in test evidence.

---

# 42. Flaky Test Policy

Flaky tests must not be ignored indefinitely.

When a test is flaky:

1. Record the failure.
2. Identify whether the product or the test is unstable.
3. Fix timing assumptions.
4. Remove uncontrolled external dependencies.
5. Use deterministic clocks and fixtures.
6. Avoid arbitrary sleep calls.
7. Quarantine only with documented approval.
8. Restore the test promptly.

Repeatedly rerunning CI until it passes is not an acceptable resolution.

---

# 43. Test Isolation

Tests must avoid dependence on:

- Execution order.
- Previous test state.
- Shared mutable fixtures.
- Public network services.
- Current system time without control.
- Production credentials.
- Developer-specific paths.

Each test should create and clean up its own state.

---

# 44. Mocking Policy

Mocking is appropriate for:

- External email provider.
- Private object storage.
- Monitoring provider.
- HTTP target responses.
- DNS resolution.
- Time.
- Random token delivery.
- Temporary dependency failures.

Mocking must not hide critical integration behavior.

For example:

- URL policy logic can use unit mocks.
- Safe Transport Gateway requires controlled integration tests.
- PostgreSQL constraints require a real test database.
- Redis lock behavior requires Redis-backed tests.

---

# 45. Skipped Test Policy

A skipped test must include:

- Clear reason.
- Tracking issue when temporary.
- Owner.
- Expected restoration condition.

Security tests must not be skipped merely to make CI pass.

---

# 46. Release Gates

---

## Gate 1 — Static Quality

Required:

- Backend formatting passes.
- Backend linting passes.
- Frontend formatting passes.
- Frontend linting passes.
- Type checking passes.
- Production builds succeed.
- No committed secrets detected.

---

## Gate 2 — Core Backend

Required:

- Unit tests pass.
- Database tests pass.
- API tests pass.
- Migration tests pass.
- Django system checks pass.

---

## Gate 3 — Authentication and Authorization

Required:

- Authentication lifecycle tests pass.
- Session-revocation tests pass.
- CSRF tests pass.
- Cross-user access tests pass.
- Administrator-boundary tests pass.

---

## Gate 4 — Target and Scope Safety

Required:

- Target validation tests pass.
- Verification tests pass.
- Scope tests pass.
- Unauthorized expansion tests pass.

---

## Gate 5 — Outbound Network Safety

Required:

- Safe Transport Gateway tests pass.
- SSRF regression suite passes.
- Redirect tests pass.
- DNS tests pass.
- Port tests pass.
- Response-size tests pass.
- Timeout tests pass.

---

## Gate 6 — Worker Safety

Required:

- Duplicate task tests pass.
- Idempotency tests pass.
- Cancellation tests pass.
- Retry-policy tests pass.
- Worker-restart tests pass.
- Stale-task tests pass.

---

## Gate 7 — Findings and Reports

Required:

- Finding-normalization tests pass.
- Evidence-redaction tests pass.
- Report-generation tests pass.
- Report-authorization tests pass.
- Hostile-content report tests pass.

---

## Gate 8 — Frontend

Required:

- Component tests pass.
- Feature tests pass.
- Accessibility checks pass.
- Responsive smoke checks pass.
- Production build passes.

---

## Gate 9 — End-to-End

Required:

- Primary passive-scan journey passes.
- Unauthorized-access journey passes.
- Cancellation journey passes.
- Report-download journey passes.

---

## Gate 10 — Active Scanning

Active scanning remains disabled unless:

- All previous gates pass.
- Active detector tests pass.
- Detector safety review is approved.
- Request-budget tests pass.
- Scope enforcement tests pass.
- Active authorization workflow passes.
- Emergency disable control is verified.

---

# 47. Release Acceptance

A release candidate may be approved only when:

- Required CI jobs pass.
- No unresolved critical defect exists.
- No unresolved high-severity security defect exists.
- Required manual checks are complete.
- Migration plan is reviewed.
- Rollback or recovery procedure exists.
- Monitoring is configured.
- Required documentation is current.
- Known limitations are recorded.
- Active scanning status is explicitly documented.

---

# 48. Accepted Testing Decisions

1. Automated tests will be the primary verification method.
2. Public systems will not be used as arbitrary automated test targets.
3. Controlled local fixtures will be used for scanner tests.
4. PostgreSQL will be used for database integration tests.
5. Redis-backed tests will verify locks and worker behavior.
6. Authorization tests will use multiple users.
7. The Safe Transport Gateway will receive a dedicated security suite.
8. SSRF tests are release-blocking.
9. Duplicate Celery delivery will be tested.
10. Scan cancellation will be tested across multiple execution stages.
11. Evidence and logs will be tested for secret redaction.
12. Report content will be tested with hostile untrusted strings.
13. Frontend tests will use accessible selectors.
14. End-to-end tests will focus on critical workflows.
15. Flaky tests will be fixed rather than repeatedly retried.
16. Every corrected security defect will receive a regression test.
17. Test environments will remain separate from production.
18. Production credentials will never be used in automated tests.
19. Active scanning will remain disabled until all required gates pass.
20. Codex, ChatGPT, Claude, and other AI coding agents may assist development but do not replace test execution or human review.
21. An AI-generated claim that tests pass is not accepted without actual command output.
22. A phase is complete only when its defined acceptance tests pass.

---

# 49. Pending Testing Decisions

The following remain open:

1. Final backend testing packages.
2. Final HTTP mocking package.
3. Final frontend testing packages.
4. Final accessibility testing package.
5. Exact coverage thresholds.
6. Exact CI provider configuration.
7. Exact browser matrix.
8. Exact supported mobile-device matrix.
9. Exact staging deployment frequency.
10. Exact performance thresholds.
11. Exact worker load-test limits.
12. Exact test-report retention.
13. Whether mutation testing will be introduced.
14. Whether database row-level security receives dedicated tests.
15. Whether browser visual-regression testing is included in the first release.
16. Exact active-detector test approval workflow.
17. Exact disaster-recovery test frequency.
18. Exact penetration-testing schedule before public release.

---

# 50. Acceptance Criteria

This test strategy is accepted when:

- Test principles are defined.
- Test environments are defined.
- Test-data rules are defined.
- Backend tests are defined.
- Frontend tests are defined.
- API tests are defined.
- Database tests are defined.
- Authorization tests are defined.
- Safe Transport Gateway tests are defined.
- SSRF tests are defined.
- Scanner tests are defined.
- Worker tests are defined.
- Report tests are defined.
- Logging and redaction tests are defined.
- Accessibility tests are defined.
- End-to-end tests are defined.
- Continuous integration jobs are defined.
- Coverage direction is defined.
- Defect classification is defined.
- Regression policy is defined.
- Release gates are defined.
- Accepted and pending decisions are recorded.

---

# 51. Next Document

The next planning document will be:

```text
docs/EXTERNAL_SERVICES.md
```

It will define:

- External service inventory.
- Purpose of each service.
- Free-tier status.
- Pricing risk.
- API-key requirements.
- Data shared with each provider.
- Privacy impact.
- Security review.
- Rate limits.
- Service availability.
- Failure behavior.
- Vendor lock-in.
- Replacement strategy.
- Approved and rejected services.
