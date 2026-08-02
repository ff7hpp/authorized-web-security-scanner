# Authorized Web Security Scanner

## Security Model

**Document Version:** 0.1  
**Project Status:** Planning  
**Project Owner:** X  
**Repository:** `authorized-web-security-scanner`  
**Related Documents:**

- `PROJECT_CHARTER.md`
- `docs/REQUIREMENTS.md`

---

# 1. Purpose

This document defines the security model for the Authorized Web Security Scanner.

It describes:

- Security objectives.
- Protected assets.
- Trust boundaries.
- Threat actors.
- Attack surfaces.
- Abuse cases.
- Required controls.
- Outbound request security.
- Authentication and authorization security.
- Worker and queue security.
- Data and report security.
- Logging and monitoring.
- Incident response.
- Security testing requirements.

The scanner is itself a security-sensitive application because it:

- Accepts user-controlled target URLs.
- Makes outbound network requests.
- Processes untrusted web content.
- Stores security findings.
- Executes asynchronous background jobs.
- Generates potentially sensitive reports.

Security controls must therefore be implemented before unrestricted functionality is enabled.

---

# 2. Security Objectives

The system must protect the following properties.

## 2.1 Confidentiality

The system must prevent unauthorized access to:

- User accounts.
- Target information.
- Verification tokens.
- Scan configurations.
- Scan findings.
- Finding evidence.
- Reports.
- Audit records.
- Application secrets.
- Infrastructure credentials.

---

## 2.2 Integrity

The system must prevent unauthorized modification of:

- User roles.
- Target ownership.
- Verification status.
- Scan scope.
- Scan status.
- Findings.
- Reports.
- Audit records.
- Scanner configuration.
- Security limits.

---

## 2.3 Availability

The system must resist avoidable resource exhaustion caused by:

- Excessive scans.
- Large responses.
- Slow targets.
- Redirect loops.
- Repeated authentication attempts.
- Excessive report generation.
- Worker queue flooding.
- High-concurrency requests.

Availability protections must not introduce unsafe automatic retries.

---

## 2.4 Authorization

The system must ensure that:

- Users access only their own resources.
- Active scans run only against verified targets.
- Every scan remains inside its stored scope.
- Administrative functions require an administrator role.
- Background workers follow the permissions stored when a task was created.
- Deleted, blocked, expired, or disabled targets cannot be scanned.

---

## 2.5 Accountability

Security-sensitive actions must be attributable to an actor.

The system must record:

- Who performed an action.
- What action was performed.
- Which resource was affected.
- When it occurred.
- Whether it succeeded.
- A safe request or correlation identifier.

---

# 3. Security Principles

The project will follow these principles:

1. Deny by default.
2. Apply least privilege.
3. Require explicit authorization.
4. Never trust user-provided URLs.
5. Treat target responses as hostile input.
6. Validate authorization on the backend.
7. Separate web requests from scan execution.
8. Minimize stored evidence.
9. Redact secrets before logging.
10. Use secure defaults.
11. Limit requests, time, concurrency, and response size.
12. Revalidate security assumptions during every scan.
13. Fail safely.
14. Record security-relevant actions.
15. Do not represent uncertain findings as confirmed.
16. Do not allow external services to become silent security dependencies.
17. Keep active scanning disabled until mandatory controls pass testing.

---

# 4. Security Scope

This model covers:

- Public web frontend.
- Backend REST API.
- Authentication and account management.
- PostgreSQL database.
- Redis message broker and cache.
- Celery workers.
- Scanner engine.
- Target verification.
- Report generation.
- Report file storage.
- External service integrations.
- Deployment configuration.
- Continuous integration.
- Administrative functions.

This model does not authorize testing of third-party systems.

---

# 5. Protected Assets

## 5.1 User Assets

- Account identifiers.
- Email addresses.
- Password hashes.
- Authentication sessions.
- Recovery credentials.
- Account settings.
- Terms acceptance records.

---

## 5.2 Target Assets

- Original target URL.
- Normalized target URL.
- Target ownership.
- Verification status.
- Verification tokens.
- Scan scopes.
- Excluded paths.
- Authorization records.

---

## 5.3 Scan Assets

- Scan configuration.
- Scan status.
- Progress events.
- Request counts.
- Findings.
- Evidence.
- Error diagnostics.
- Task identifiers.

---

## 5.4 Report Assets

- Generated PDF files.
- Report storage references.
- Checksums.
- Temporary download credentials.
- Report versions.
- Download history.

---

## 5.5 Platform Assets

- Django secret key.
- Database credentials.
- Redis credentials.
- Storage credentials.
- Email provider credentials.
- Monitoring credentials.
- Deployment tokens.
- GitHub secrets.
- Signing keys.
- Environment variables.

---

## 5.6 Security Assets

- Audit logs.
- Rate-limit state.
- Blocklists.
- Scanner limits.
- Verification policies.
- Security test results.
- Incident records.

---

# 6. System Actors

## 6.1 Anonymous Visitor

An unauthenticated person interacting with public endpoints.

Potential risks:

- Registration abuse.
- Login attacks.
- Password reset abuse.
- Endpoint enumeration.
- Rate-limit bypass.
- Automated scraping.

---

## 6.2 Authenticated User

A valid user account.

Potential risks:

- Attempting to access another user's resources.
- Adding unauthorized targets.
- Expanding scan scope.
- Queue flooding.
- Report abuse.
- Storing malicious target data.
- Attempting SSRF through target URLs.

---

## 6.3 Malicious Authenticated User

A user intentionally trying to misuse the scanner.

Potential goals:

- Reach internal infrastructure.
- Reach cloud metadata services.
- Scan third-party systems.
- Exhaust worker resources.
- access another user's reports.
- inject content into logs or reports.
- bypass verification.
- manipulate scan status.

---

## 6.4 Administrator

A privileged platform user.

Potential risks:

- Account compromise.
- Excessive access.
- Accidental configuration changes.
- Misuse of audit access.
- Disabling security restrictions.

Administrator activity must receive stronger monitoring.

---

## 6.5 Background Worker

An internal process executing scan and report tasks.

Potential risks:

- Running stale authorization.
- Executing duplicate jobs.
- Processing tampered task data.
- Exposing secrets in logs.
- Consuming excessive resources.
- Continuing after cancellation.

---

## 6.6 External Target

A website or application being assessed.

The target must be treated as untrusted.

It may:

- Respond slowly.
- Return malformed content.
- Return extremely large content.
- Redirect to internal addresses.
- Return malicious filenames.
- Return compressed data bombs.
- Attempt parser attacks.
- Change DNS answers.
- Return sensitive information.

---

## 6.7 External Service Provider

Examples may include:

- Email service.
- Object storage.
- Monitoring.
- Error tracking.
- Hosting.
- Managed database.
- Managed Redis.

External services must not be trusted beyond their documented purpose.

---

# 7. Trust Boundaries

## 7.1 Browser to Frontend

Data crossing this boundary is untrusted.

The frontend must not be treated as a security control.

Users may modify:

- JavaScript.
- Network requests.
- Hidden fields.
- Local storage.
- Route parameters.
- API payloads.

---

## 7.2 Frontend to Backend API

Every API request must be validated for:

- Authentication.
- Account status.
- Authorization.
- Resource ownership.
- Input format.
- Rate limits.
- Operation state.

---

## 7.3 Backend API to Database

The backend must use:

- Django ORM or reviewed parameterized queries.
- Restricted database credentials.
- Database constraints.
- Transactions for critical state changes.
- Controlled migrations.

---

## 7.4 Backend API to Redis

Redis must not be publicly exposed.

Redis usage must be limited to:

- Approved cache data.
- Rate-limit state.
- Queue messages.
- Safe temporary state.

Sensitive values must not be stored unnecessarily.

---

## 7.5 Redis to Celery Worker

Task messages must contain identifiers rather than complete sensitive objects whenever possible.

The worker must retrieve current state from the database before execution.

A task message must not be treated as proof of authorization.

---

## 7.6 Worker to External Target

This is the highest-risk trust boundary.

Every outbound request must pass:

- Target status checks.
- Authorization checks.
- Scope checks.
- URL normalization.
- DNS validation.
- IP validation.
- Port validation.
- Redirect validation.
- Request budget checks.
- Time limits.
- Response size limits.

---

## 7.7 Backend to Report Storage

Report storage must be private.

Direct public file access must not be enabled.

Report downloads must use:

- An authorized backend endpoint, or
- A short-lived signed download mechanism.

---

## 7.8 Application to External Services

All external integrations must define:

- Data sent.
- Authentication used.
- Timeout behavior.
- Failure behavior.
- Privacy impact.
- Rate limits.
- Replacement strategy.

---

# 8. Threat Categories

The project will consider at least the following threat categories:

- Spoofing.
- Tampering.
- Repudiation.
- Information disclosure.
- Denial of service.
- Elevation of privilege.
- Server-Side Request Forgery.
- Broken object-level authorization.
- Injection.
- Session compromise.
- Secret exposure.
- Supply-chain compromise.
- Queue abuse.
- Unsafe file handling.
- Log injection.
- Report injection.

---

# 9. Primary Abuse Cases

## ABUSE-001 — Scanning an Unauthorized Website

An authenticated user submits a third-party domain and attempts active scanning.

Required controls:

- Target verification.
- Authorization confirmation.
- Stored scan scope.
- Active scan eligibility checks.
- Audit logging.
- Account suspension workflow.

---

## ABUSE-002 — Accessing Internal Services

A user submits a target that resolves to:

- Localhost.
- Private network addresses.
- Link-local addresses.
- Cloud metadata services.
- Internal hostnames.

Required controls:

- URL normalization.
- DNS resolution checks.
- IPv4 and IPv6 classification.
- Port restrictions.
- Redirect validation.
- DNS rebinding defenses.
- Outbound network restrictions where available.

---

## ABUSE-003 — Redirecting to an Internal Address

An apparently valid public URL redirects to an unsafe destination.

Required controls:

- Disable automatic redirects.
- Inspect each redirect manually.
- Resolve and validate every redirect host.
- Enforce maximum redirect count.
- Reject redirects outside scope.
- Reject HTTPS downgrade when prohibited.

---

## ABUSE-004 — DNS Rebinding

A hostname initially resolves to a public IP and later resolves to a private IP.

Required controls:

- Validate all resolved addresses.
- Use controlled connection behavior.
- Recheck destinations where required.
- Reject mixed safe and unsafe DNS results.
- Apply network-level egress restrictions when possible.
- Test rebinding scenarios.

---

## ABUSE-005 — Accessing Another User's Resource

A user modifies an identifier to retrieve another user's:

- Target.
- Scan.
- Finding.
- Report.
- Verification record.

Required controls:

- Backend ownership filtering.
- Object-level authorization.
- Non-sequential identifiers where appropriate.
- Negative authorization tests.
- Audit suspicious failures.

---

## ABUSE-006 — Queue Flooding

A user submits excessive scans or report tasks.

Required controls:

- Per-account quotas.
- Per-target concurrency.
- Global concurrency.
- Rate limiting.
- Duplicate submission protection.
- Queue depth monitoring.
- Administrative circuit breaker.

---

## ABUSE-007 — Oversized or Slow Response

A target returns excessive content or deliberately responds slowly.

Required controls:

- Connection timeout.
- Read timeout.
- Total task timeout.
- Streaming response handling.
- Maximum response size.
- Maximum decompressed size.
- Cancellation support.
- Request budget.

---

## ABUSE-008 — Malicious Content in Logs

A target returns control characters or deceptive text that enters logs.

Required controls:

- Structured logging.
- Newline and control-character handling.
- Length limits.
- Output encoding in log viewers.
- Redaction.
- No raw response logging.

---

## ABUSE-009 — Malicious Content in PDF Reports

A target or finding contains markup intended to alter a generated report.

Required controls:

- Escape all untrusted text.
- Restrict supported formatting.
- Reject external resource loading.
- Limit text length.
- Sanitize filenames.
- Test report rendering with hostile strings.

---

## ABUSE-010 — Verification Token Theft

A verification token is guessed, leaked, or reused.

Required controls:

- Cryptographically secure random tokens.
- Token expiration.
- Token rotation.
- Secure storage.
- Attempt limits.
- Do not expose tokens in normal logs.
- Bind each token to one user and target.

---

## ABUSE-011 — Session Theft

A user's authentication credential is stolen.

Required controls:

- Secure transport.
- Short credential lifetime.
- Secure cookie settings when cookies are used.
- Token rotation.
- Logout and revocation.
- Session activity logging.
- Re-authentication for sensitive actions.

---

## ABUSE-012 — Privilege Escalation

A standard user attempts to become an administrator.

Required controls:

- Role changes restricted to privileged workflows.
- Role fields ignored in user-controlled registration payloads.
- Backend permission enforcement.
- Audit all role changes.
- Database constraints where appropriate.
- Tests for mass-assignment vulnerabilities.

---

## ABUSE-013 — Secret Leakage

Secrets appear in:

- Git history.
- Logs.
- Error responses.
- Task payloads.
- Reports.
- Frontend bundles.

Required controls:

- Environment-based configuration.
- Secret scanning.
- Redaction.
- Restricted error messages.
- No secrets in browser-delivered code.
- Rotation procedure.

---

## ABUSE-014 — Duplicate Worker Execution

The same task is delivered more than once.

Required controls:

- Idempotent task design.
- Database state checks.
- Task execution locks.
- Finding deduplication.
- Safe repeated completion handling.
- Unique task identifiers.

---

## ABUSE-015 — Scan Continues After Authorization Changes

A target is disabled, deleted, or loses verification while a scan is queued.

Required controls:

- Recheck target state before worker execution.
- Recheck scope before each scan stage.
- Stop queued tasks for blocked targets.
- Record cancellation reason.
- Do not rely only on creation-time authorization.

---

# 10. Authentication Security

## 10.1 Authentication Decision

The final credential transport design will be confirmed during architecture design.

Regardless of implementation, it must support:

- Short-lived access authorization.
- Secure renewal.
- Logout.
- Revocation.
- Expiration.
- Account suspension.
- Credential rotation.
- Protection against token theft.

Long-lived authentication credentials must not be stored in browser local storage.

---

## 10.2 Password Requirements

Passwords must:

- Be hashed using Django's supported secure password hashing.
- Never be logged.
- Never be returned by APIs.
- Never be stored in reversible form.
- Be checked against reasonable strength rules.
- Support secure reset.

Argon2 should be evaluated as the preferred password hasher.

---

## 10.3 Authentication Responses

Authentication errors must not reveal:

- Whether an email exists.
- Whether a username exists.
- Whether an account is suspended before authentication.
- Internal validation details.

---

## 10.4 Authentication Rate Limits

Rate limits must exist for:

- Registration.
- Login.
- Password reset.
- Token refresh.
- Email verification.
- Verification-token generation.

Limits should consider both:

- Source network.
- Account or identity identifier.

---

## 10.5 Sensitive Account Actions

The system should require recent authentication for:

- Password change.
- Email change.
- Account deletion.
- Administrator promotion.
- Security setting changes.
- Viewing or rotating sensitive credentials.

---

## 10.6 Administrator Protection

Administrator accounts should support:

- Multi-factor authentication.
- Shorter session lifetime.
- Re-authentication for sensitive actions.
- Stronger monitoring.
- No shared administrator accounts.

---

# 11. Authorization Security

## 11.1 Backend Enforcement

Authorization must be enforced by the backend on every protected operation.

Frontend route protection is for user experience only.

---

## 11.2 Ownership Rules

A standard user may access a resource only when:

```text
resource.owner_id == authenticated_user.id
```

Indirect ownership must also be validated.

Example:

```text
finding.scan.target.owner_id == authenticated_user.id
```

---

## 11.3 Administrator Access

Administrator access must:

- Use dedicated permission checks.
- Avoid silently bypassing all ownership controls.
- Be limited to necessary operations.
- Be audited.

---

## 11.4 State-Based Authorization

Authorization depends on resource state.

Examples:

- A disabled target cannot be scanned.
- An unverified target cannot use active profiles.
- A completed scan cannot be started again under the same record.
- A cancelled task cannot generate new findings.
- An expired report link cannot be downloaded.

---

## 11.5 Mass Assignment Protection

API serializers must explicitly define writable fields.

Users must not control fields such as:

- Role.
- Owner.
- Verification status.
- Scan status.
- Finding validation state controlled by the scanner.
- Administrator flags.
- Worker task identifier.

---

# 12. Target Verification Security

## 12.1 Verification Methods

Initially approved methods:

- DNS TXT record.
- Hosted verification file.
- HTML meta tag.

Each method must have separate validation rules.

---

## 12.2 Token Generation

Verification tokens must be:

- Generated using a cryptographically secure random generator.
- Unique.
- Expiring.
- Bound to one target.
- Bound to one user.
- Rotatable.
- Invalidated after successful replacement or deletion.

---

## 12.3 Verification Limitations

Verification proves control over a technical location at a point in time.

It does not permanently prove:

- Legal authorization.
- Continued ownership.
- Authorization over every subdomain.
- Authorization over unrelated ports.
- Authorization over third-party hosted services.

---

## 12.4 Verification Revalidation

Verification must be invalidated or reviewed when:

- Hostname changes.
- Scope expands.
- Ownership may have changed.
- Verification expires.
- An administrator blocks the target.
- Repeated suspicious behavior is detected.

---

# 13. SSRF and Outbound Request Security

## 13.1 Allowed Protocols

The scanner may support only:

```text
https
http
```

Unsupported schemes must be rejected.

---

## 13.2 URL Rejection Rules

Reject URLs containing:

- Embedded usernames.
- Embedded passwords.
- Fragments when inappropriate.
- Invalid control characters.
- Unsupported ports.
- Unsupported protocols.
- Ambiguous host representations.
- Missing hostname.
- Invalid internationalized domain names.

---

## 13.3 Address Validation

The scanner must reject addresses classified as:

- Loopback.
- Private.
- Link-local.
- Reserved.
- Multicast.
- Unspecified.
- Broadcast.
- Documentation-only where appropriate.
- Cloud metadata destinations.
- Internal network ranges configured by the operator.

Validation must cover IPv4 and IPv6.

---

## 13.4 DNS Rules

The scanner must:

- Resolve hostnames through a controlled resolver.
- Inspect all returned addresses.
- Reject the hostname if any relevant answer is unsafe.
- Avoid trusting user-controlled DNS indefinitely.
- Handle DNS failure safely.
- Limit resolution retries.

---

## 13.5 Redirect Rules

The HTTP client must not automatically follow redirects.

For each redirect:

1. Read the `Location` value.
2. Resolve it against the current URL.
3. Normalize the destination.
4. Validate the scheme.
5. Validate the hostname.
6. Resolve DNS.
7. Validate every resolved address.
8. Validate the port.
9. Confirm that the destination remains in scope.
10. Enforce the redirect limit.

---

## 13.6 Port Rules

Initial allowed ports:

```text
443
80
```

Additional development ports may be added only through administrator-controlled configuration.

The scanner must not perform arbitrary port scanning.

---

## 13.7 Request Limits

Every request must use:

- Connection timeout.
- Read timeout.
- Total operation timeout.
- Maximum redirect count.
- Maximum response bytes.
- Maximum decompressed bytes.
- Approved HTTP methods.
- Restricted request headers.

---

## 13.8 Allowed Methods

Passive scans should normally use:

```text
HEAD
GET
```

Any additional method requires a detector-specific security review.

---

## 13.9 Outbound Headers

The scanner must not forward:

- User authentication cookies.
- Platform authorization headers.
- Internal service headers.
- Browser credentials.
- Infrastructure metadata.

The scanner should use a clear scanner-specific `User-Agent`.

---

## 13.10 Network-Level Defense

Where hosting supports it, scanner workers should use outbound network restrictions.

Application-level validation remains mandatory even when network controls exist.

---

# 14. Scanner Engine Security

## 14.1 Detector Isolation

Each detector must define:

- Detector identifier.
- Detector version.
- Scan type.
- Required request methods.
- Maximum request count.
- Maximum duration.
- Allowed paths.
- Expected output.
- Failure behavior.

---

## 14.2 Passive Detector Safety

Passive detectors must not:

- Submit forms.
- Change data.
- Authenticate into targets.
- Upload files.
- Execute destructive payloads.
- Perform high-volume crawling.

---

## 14.3 Active Detector Safety

An active detector must not be enabled until:

- Target verification passes.
- Authorization is confirmed.
- Scope is frozen for the scan.
- Request limits are calculated.
- Audit entry is created.
- The detector has automated tests.
- The detector receives explicit approval.

---

## 14.4 Active Scan Snapshot

When a scan is created, the system should store an immutable snapshot of:

- Target identifier.
- Verified hostname.
- Verification state.
- Scan profile version.
- Scope.
- Limits.
- Authorization confirmation.
- User who started the scan.

The worker must still recheck current blocking conditions before execution.

---

## 14.5 Finding Accuracy

Detectors must distinguish between:

- Confirmed.
- Likely.
- Potential.
- Informational.
- Passed.
- Inconclusive.
- Error.

A single HTTP status code must not normally prove a vulnerability.

---

# 15. Celery and Worker Security

## 15.1 Worker Isolation

Workers should run:

- Separately from the web API.
- With minimal operating-system permissions.
- Without unnecessary filesystem access.
- Without unnecessary infrastructure credentials.
- With resource limits when supported.

---

## 15.2 Task Payloads

Task messages should contain:

```text
scan_id
task_id
```

Workers should load current scan data from the database.

Task payloads must not contain:

- Passwords.
- API keys.
- Authentication tokens.
- Full findings.
- Full target responses.

---

## 15.3 Task Idempotency

A task must safely handle duplicate execution.

Before execution, the worker must check:

- Current scan status.
- Existing task lock.
- Cancellation status.
- Target status.
- Verification requirements.
- Scope validity.

---

## 15.4 Task Time Limits

Celery tasks must use:

- Soft time limit.
- Hard time limit.
- Detector-specific timeout.
- Controlled retry count.

---

## 15.5 Retry Policy

Retries may be allowed for temporary failures such as:

- Brief network failure.
- Temporary Redis failure.
- Temporary database connection failure.

Retries must not be used for:

- Authorization failure.
- Scope violation.
- Blocked destination.
- Invalid target.
- User cancellation.
- Prohibited port.
- Verification failure.

---

## 15.6 Cancellation

Cancellation must:

- Set a persistent cancellation state.
- Prevent new detector execution.
- Be checked between operations.
- Preserve completed safe results.
- Record partial completion.
- Avoid presenting a cancelled scan as fully completed.

---

# 16. Database Security

## 16.1 Credentials

The application must use separate credentials for:

- Development.
- Testing.
- Production.

Production credentials must not be used locally.

---

## 16.2 Least Privilege

The application database user must have only the permissions required for normal operation.

Administrative database credentials must not be used by the web application.

---

## 16.3 Data Constraints

Database constraints should protect:

- Unique user emails.
- Valid scan statuses.
- Valid severity values.
- Valid confidence values.
- Ownership relationships.
- One active verification token where applicable.
- Consistent report versions.

---

## 16.4 Transactions

Transactions must be used for critical operations such as:

- Creating a scan and audit record.
- Updating final scan statistics.
- Generating report versions.
- Changing target verification.
- Cancelling a scan.

---

## 16.5 Direct Database Exposure

The production database must not be publicly accessible without provider-level access controls.

---

# 17. Redis Security

Redis must:

- Require authentication where supported.
- Use encrypted transport where supported.
- Be inaccessible from the public internet when possible.
- Use environment-managed credentials.
- Avoid permanent storage of secrets.
- Use expiration for temporary cache entries.
- Use isolated environments for development and production.

Redis must not be treated as the authoritative source for permanent scan state.

---

# 18. Report Security

## 18.1 Private Storage

Reports must be stored privately.

Public bucket access must be disabled.

---

## 18.2 Authorized Download

Before report download, the backend must verify:

- Authentication.
- Account status.
- Report ownership.
- Report status.
- Report expiration.
- Administrative permission when applicable.

---

## 18.3 Temporary Links

Signed links, when used, must:

- Expire quickly.
- Be difficult to guess.
- Be created only after authorization.
- Not contain sensitive internal identifiers unnecessarily.

---

## 18.4 Report Content

Reports must not include:

- Authentication cookies.
- Authorization headers.
- API keys.
- Passwords.
- Full sensitive responses.
- Internal stack traces.
- Internal storage paths.
- Unnecessary personal information.

---

## 18.5 Report Integrity

Generated reports should have:

- Cryptographic checksum.
- Generation timestamp.
- Report version.
- Scan identifier.
- Generator version.

---

# 19. Logging Security

## 19.1 Structured Logging

Application logs should use structured fields such as:

- Timestamp.
- Level.
- Event name.
- Request identifier.
- User identifier where appropriate.
- Resource identifier.
- Outcome.
- Safe diagnostic code.

---

## 19.2 Prohibited Log Data

Logs must not contain:

- Plain-text passwords.
- Access tokens.
- Refresh tokens.
- API keys.
- Full cookies.
- Authorization headers.
- Verification tokens.
- Database connection strings.
- Private keys.
- Full target response bodies.

---

## 19.3 Log Injection Protection

Untrusted values must be:

- Length limited.
- Escaped or structured.
- Cleansed of unsafe control characters where needed.
- Rendered safely in administrative interfaces.

---

## 19.4 Audit Logs

Audit logs must be logically append-only.

Normal users must not:

- Modify audit entries.
- Delete audit entries.
- View system-wide audit activity.

---

## 19.5 Error Responses

User-facing API errors must not reveal:

- Stack traces.
- File paths.
- Environment variables.
- Database details.
- Redis details.
- Worker internals.
- Secret values.

Errors should contain a safe diagnostic request identifier.

---

# 20. Frontend Security

The frontend must:

- Avoid storing long-lived secrets in local storage.
- Encode untrusted output.
- Avoid rendering raw HTML from findings.
- Use safe URL handling.
- Prevent open redirects.
- Display generic authentication errors.
- Avoid exposing administrative functions through client-side checks alone.
- Protect sensitive pages from browser caching where necessary.
- Avoid embedding environment secrets in frontend builds.

Any frontend environment variable included in the compiled application must be considered public.

---

# 21. API Security

The API must provide:

- Versioned endpoints.
- Input validation.
- Authentication.
- Object-level authorization.
- Rate limiting.
- Pagination.
- Maximum request-body limits.
- Consistent errors.
- Request identifiers.
- Secure CORS configuration.
- CSRF protection where cookies are used.
- Safe content types.
- Method restrictions.

---

# 22. File Handling Security

The initial application should avoid user-uploaded files unless required.

If file uploads are added later, controls must include:

- File size limits.
- Extension validation.
- MIME validation.
- Content inspection.
- Randomized storage names.
- Private storage.
- No executable permissions.
- Malware scanning where appropriate.
- Safe download headers.

Target-provided filenames must never be used directly as local filesystem paths.

---

# 23. Secret Management

## 23.1 Secret Locations

Real secrets must exist only in:

- Local uncommitted environment files.
- GitHub encrypted secrets.
- Hosting-provider environment variables.
- Approved secret-management services.

---

## 23.2 Repository Rules

The repository must exclude:

```text
.env
.env.local
.env.production
*.pem
*.key
credentials.json
secrets.json
```

The repository may include:

```text
.env.example
```

with placeholder values only.

---

## 23.3 Secret Rotation

When a secret is exposed:

1. Revoke it.
2. Generate a replacement.
3. Update authorized environments.
4. Remove active use of the old value.
5. Review logs and access history.
6. Document the incident.
7. Remove it from Git history when required.

Deleting only the current file is not sufficient.

---

# 24. Dependency and Supply-Chain Security

Dependencies must be evaluated for:

- Official source.
- Maintenance activity.
- License.
- Known vulnerabilities.
- Necessity.
- Transitive dependencies.
- Update strategy.

The project should use:

- Locked dependency versions.
- Automated dependency alerts.
- Dependency review in pull requests.
- Security update procedures.
- Minimal dependency count.

Install scripts and unfamiliar packages require review before execution.

---

# 25. Deployment Security

Production deployment must include:

- `DEBUG=False`.
- Strong secret key.
- Restricted allowed hosts.
- HTTPS enforcement.
- Secure proxy configuration.
- Secure cookies where used.
- HSTS after HTTPS validation.
- Security middleware.
- Restricted CORS.
- Restricted CSRF origins.
- Private database access.
- Private Redis access.
- Environment separation.
- Health checks.
- Error monitoring.
- Backup procedures.
- Deployment security checks.

Before production deployment, run:

```text
python manage.py check --deploy
```

---

# 26. Environment Separation

The project will use separate environments:

- Local development.
- Automated testing.
- Staging.
- Production.

Each environment must use separate:

- Database.
- Redis instance or namespace.
- Storage.
- Secrets.
- Email configuration.
- Monitoring configuration.

Test data must not be copied into production.

Production data must not be copied into development without approved sanitization.

---

# 27. Monitoring and Detection

The platform should monitor:

- Authentication failures.
- Suspicious verification attempts.
- Repeated blocked SSRF destinations.
- Queue depth.
- Scan failure rate.
- Worker crashes.
- Unusual report downloads.
- Administrator actions.
- Excessive scan creation.
- Excessive response sizes.
- Repeated scope violations.
- Secret-scanning alerts.
- Dependency vulnerabilities.

Alerts must avoid including secrets or full sensitive evidence.

---

# 28. Incident Response

## 28.1 Security Incident Examples

- Exposed secret.
- Unauthorized report access.
- Cross-user data access.
- Worker reaching an internal destination.
- Verification bypass.
- Administrator compromise.
- Database exposure.
- Supply-chain compromise.
- Active scanning outside authorized scope.

---

## 28.2 Initial Response Process

For a suspected incident:

1. Record the incident time.
2. Preserve relevant safe logs.
3. Disable affected functionality when necessary.
4. Revoke exposed credentials.
5. Stop affected workers.
6. Block abusive accounts or targets.
7. Determine affected resources.
8. Restore secure configuration.
9. Notify affected parties when required.
10. Document corrective actions.
11. Add regression tests.

---

## 28.3 Emergency Controls

Administrators must be able to:

- Disable all scan creation.
- Disable active profiles.
- Stop worker consumption.
- Block a target.
- Suspend an account.
- Revoke report links.
- Rotate platform secrets.
- Disable an external integration.

---

# 29. Data Retention and Deletion Security

The retention policy must define:

- How long scans are stored.
- How long findings are stored.
- How long evidence is stored.
- How long reports are stored.
- How long audit logs are stored.
- Whether deleted records are soft deleted.
- When backups expire.

Security evidence should not be retained longer than necessary.

Audit records may require longer retention than normal user content.

---

# 30. Security Testing Requirements

## 30.1 Authentication Tests

Test:

- Invalid credentials.
- Rate limits.
- Credential expiration.
- Logout.
- Revocation.
- Suspended accounts.
- Password reset reuse.
- Generic error responses.

---

## 30.2 Authorization Tests

Test:

- Cross-user target access.
- Cross-user scan access.
- Cross-user finding access.
- Cross-user report access.
- Unauthorized role changes.
- Disabled target scanning.
- Unverified active scanning.
- Administrator boundary checks.

---

## 30.3 SSRF Tests

Test:

- `127.0.0.1`
- `::1`
- Private IPv4 ranges.
- Private IPv6 ranges.
- Link-local ranges.
- Cloud metadata addresses.
- Encoded IP formats.
- DNS responses with unsafe addresses.
- Redirects to unsafe addresses.
- Redirect loops.
- Unsupported schemes.
- Unsupported ports.
- Embedded credentials.
- Oversized responses.
- Slow responses.
- DNS rebinding simulations.

---

## 30.4 Worker Tests

Test:

- Duplicate task delivery.
- Cancellation.
- Worker restart.
- Timeout.
- Retry limits.
- Stale authorization.
- Target disabled after queueing.
- Scope changed after queueing.
- Redis interruption.
- Database interruption.

---

## 30.5 Logging Tests

Test that logs redact:

- Passwords.
- Tokens.
- Cookies.
- Authorization headers.
- API keys.
- Verification tokens.
- Database URLs.

---

## 30.6 Report Tests

Test:

- Cross-user download denial.
- Expired link denial.
- Malicious markup escaping.
- Long content handling.
- Missing storage object.
- Checksum creation.
- Report versioning.

---

# 31. Security Release Gates

Active scanning must remain disabled until all P0 security gates pass.

## Gate 1 — Identity

- Authentication implemented.
- Password protection tested.
- Session or token lifecycle tested.
- Account status enforcement tested.

## Gate 2 — Authorization

- Ownership enforcement implemented.
- Administrative permissions implemented.
- Cross-user access tests passing.

## Gate 3 — Target Verification

- Verification tokens implemented.
- At least one verification method tested.
- Verification expiration implemented.
- Verification bypass tests passing.

## Gate 4 — Outbound Request Protection

- URL normalization implemented.
- SSRF protections implemented.
- Redirect validation implemented.
- Port restrictions implemented.
- Response limits implemented.
- SSRF tests passing.

## Gate 5 — Worker Safety

- Task idempotency implemented.
- Cancellation implemented.
- Task timeouts configured.
- Retry limits configured.
- Worker security tests passing.

## Gate 6 — Audit and Monitoring

- Critical audit events implemented.
- Secret redaction tested.
- Security alerts defined.
- Emergency scan-disable control available.

## Gate 7 — Active Detector Review

Each active detector must have:

- Documented purpose.
- Defined request budget.
- Defined scope behavior.
- Safety review.
- Automated tests.
- Explicit approval.

---

# 32. Security Decisions

The following decisions are currently accepted:

1. The scanner is authorization-based.
2. Active scanning requires verified targets.
3. Passive scanning is implemented first.
4. Automatic redirects are disabled in the outbound client.
5. Every redirect destination is revalidated.
6. Arbitrary port scanning is prohibited.
7. Worker tasks use database identifiers rather than sensitive payloads.
8. Redis is not the permanent source of scan truth.
9. Reports are private by default.
10. Scanner evidence is minimized and sanitized.
11. Long-lived credentials must not be stored in browser local storage.
12. Security checks are enforced by the backend.
13. Production secrets never enter the repository.
14. Active scanning remains disabled until release gates pass.
15. Findings require severity, confidence, and validation status.

---

# 33. Open Security Decisions

The following decisions remain pending:

1. Final authentication mechanism.
2. Access credential lifetime.
3. Refresh or session credential lifetime.
4. Multi-factor authentication provider.
5. Verification expiration period.
6. Exact outbound networking architecture.
7. DNS resolver strategy.
8. Report storage provider.
9. Report retention period.
10. Audit retention period.
11. Per-user scan quota.
12. Per-target scan quota.
13. Global worker limits.
14. Monitoring provider.
15. Error tracking provider.
16. Email provider.
17. Backup encryption strategy.
18. Active detector approval process.

---

# 34. Acceptance Criteria

This security model is accepted when:

- Protected assets are identified.
- Trust boundaries are defined.
- Threat actors are defined.
- Primary abuse cases are documented.
- Authentication requirements are documented.
- Authorization requirements are documented.
- Target verification requirements are documented.
- SSRF protections are documented.
- Worker security is documented.
- Database and Redis security are documented.
- Report security is documented.
- Logging and monitoring requirements are documented.
- Incident response requirements are documented.
- Security testing requirements are documented.
- Active-scan release gates are defined.
- Open decisions are clearly recorded.

---

# 35. Next Document

The next planning document will be:

```text
docs/ARCHITECTURE.md
```

It will define:

- Architectural style.
- System components.
- Component responsibilities.
- Data flow.
- Frontend architecture.
- Backend architecture.
- Worker architecture.
- Database architecture.
- Report architecture.
- Deployment topology.
- Failure handling.
- Scalability strategy.
- Technology decisions.
