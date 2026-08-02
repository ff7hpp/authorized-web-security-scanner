# Authorized Web Security Scanner

## Software Requirements Specification

**Document Version:** 0.1  
**Project Status:** Planning  
**Project Owner:** X  
**Repository:** `authorized-web-security-scanner`  
**Related Document:** `PROJECT_CHARTER.md`

---

# 1. Purpose

This document defines the functional requirements, non-functional requirements, user roles, workflows, validation rules, security requirements, edge cases, and acceptance criteria for the Authorized Web Security Scanner.

The purpose of this document is to remove ambiguity before implementation begins.

No production code should be implemented until the core requirements, architecture, and security model have been reviewed.

---

# 2. Product Summary

The Authorized Web Security Scanner is a defensive web security platform.

It allows authorized users to:

1. Create an account.
2. Add a website or web application.
3. Verify ownership or testing authorization.
4. Define the permitted scan scope.
5. Run controlled passive security checks.
6. Monitor scan progress.
7. Review security findings.
8. Receive remediation guidance.
9. Generate professional reports.
10. Review historical scans.

The platform must not operate as an unrestricted offensive security scanner.

---

# 3. Requirement Terminology

The following keywords are used throughout this document:

- **MUST:** Mandatory requirement.
- **MUST NOT:** Prohibited behavior.
- **SHOULD:** Strongly recommended requirement.
- **SHOULD NOT:** Behavior that should normally be avoided.
- **MAY:** Optional capability.
- **TBD:** Decision has not yet been finalized.

---

# 4. User Roles

## 4.1 Anonymous Visitor

An anonymous visitor is a person who has not signed in.

An anonymous visitor may:

- View the public landing page.
- View general product information.
- Register a new account.
- Request a password reset.
- Sign in.

An anonymous visitor must not:

- Add targets.
- View targets.
- Start scans.
- View scan results.
- Download reports.
- Access administrative features.

---

## 4.2 Standard User

A standard user may:

- View and update their profile.
- Manage their own targets.
- Verify their own targets.
- Create scan scopes.
- Start allowed scans.
- Cancel eligible scans.
- View their own scan history.
- View their own findings.
- Generate reports.
- Download their own reports.
- Delete eligible personal data.

A standard user must not:

- Access another user's information.
- Scan an unverified target using active checks.
- Modify scanner system limits.
- View administrative audit records.
- Manage other accounts.

---

## 4.3 Administrator

An administrator may:

- View users.
- Suspend or reactivate accounts.
- Review target verification records.
- Review scan activity.
- Review audit logs.
- Configure platform limits.
- Review failed background tasks.
- Disable dangerous or unstable scan checks.
- Manage system-wide scan profiles.
- Review service health.

Administrator actions must be recorded in audit logs.

---

## 4.4 Background Worker

The background worker is a trusted internal system actor.

It may:

- Receive scan jobs.
- Update scan status.
- Execute permitted scan checks.
- Store scan events.
- Store findings.
- Generate reports.
- Record task errors.

The background worker must not execute a scan outside the stored authorization and scope.

---

# 5. Main Domain Entities

The initial system will contain the following domain entities.

## 5.1 User

Represents a registered platform account.

Expected information:

- Unique identifier.
- Username.
- Email address.
- Password hash.
- Role.
- Account status.
- Email verification status.
- Date created.
- Date updated.
- Last login date.

---

## 5.2 Target

Represents a website or web application submitted for authorized scanning.

Expected information:

- Unique identifier.
- Owner.
- Display name.
- Original URL.
- Normalized URL.
- Scheme.
- Hostname.
- Allowed port.
- Verification status.
- Active status.
- Date created.
- Date updated.

---

## 5.3 Target Verification

Represents evidence that a user controls or is authorized to test a target.

Expected information:

- Unique identifier.
- Target.
- Verification method.
- Verification token.
- Verification status.
- Verification expiration.
- Verification attempts.
- Date verified.
- Failure reason.

---

## 5.4 Scan Scope

Defines what the scanner is allowed to access.

Expected information:

- Target.
- Allowed hostname.
- Allowed subdomains.
- Allowed paths.
- Excluded paths.
- Allowed ports.
- Maximum requests.
- Maximum scan duration.
- Maximum concurrency.
- Redirect policy.

---

## 5.5 Scan Profile

Represents a predefined set of scanner checks.

Initial profiles:

- Passive Basic.
- Passive Extended.
- Authorized Active Basic.
- Custom Administrator Profile.

Active profiles must not be available for unverified targets.

---

## 5.6 Scan

Represents one execution of a scan profile against one authorized target.

Expected information:

- Unique identifier.
- Target.
- User who started the scan.
- Scan profile.
- Scan status.
- Progress percentage.
- Current stage.
- Start time.
- Completion time.
- Cancellation time.
- Failure reason.
- Request count.
- Finding statistics.
- Worker task identifier.

---

## 5.7 Scan Event

Represents an event or progress message produced during a scan.

Expected information:

- Scan.
- Event type.
- Event level.
- Message.
- Safe metadata.
- Timestamp.

Sensitive data must not be included in scan events.

---

## 5.8 Finding

Represents a potential or confirmed security issue.

Expected information:

- Scan.
- Category.
- Title.
- Severity.
- Confidence.
- Validation status.
- Affected location.
- Description.
- Security impact.
- Recommendation.
- Safe evidence summary.
- Detector identifier.
- Date detected.

---

## 5.9 Finding Evidence

Represents evidence associated with a finding.

Evidence may include:

- HTTP status code.
- Relevant header names.
- Sanitized response excerpt.
- Certificate metadata.
- Request method.
- Safe affected URL.
- Detector notes.

Evidence must not contain:

- Authentication tokens.
- Session cookies.
- Passwords.
- Private keys.
- Full personal records.
- Unnecessary complete response bodies.

---

## 5.10 Report

Represents a generated scan report.

Expected information:

- Scan.
- Report status.
- File storage reference.
- File size.
- File checksum.
- Generated date.
- Expiration date.
- Download count.

---

## 5.11 Audit Log

Represents a security-relevant platform action.

Expected information:

- Actor.
- Action.
- Resource type.
- Resource identifier.
- Timestamp.
- IP address or safe network metadata.
- Result.
- Safe additional context.

Audit records must not expose credentials or secret values.

---

# 6. Authentication Requirements

## AUTH-001 — User Registration

The system must allow a new user to create an account using:

- Username.
- Email address.
- Password.
- Password confirmation.
- Acceptance of the terms of authorized use.

The system must reject:

- Duplicate email addresses.
- Invalid email formats.
- Weak passwords.
- Mismatched passwords.
- Missing authorization agreement.

---

## AUTH-002 — Password Storage

Passwords must never be stored in plain text.

The backend must use a secure password hashing algorithm supported by Django.

Argon2 is preferred when deployment compatibility permits it.

---

## AUTH-003 — Login

A registered active user must be able to sign in using approved credentials.

The system must return a generic authentication error without revealing whether a username or email exists.

---

## AUTH-004 — Token Management

The API authentication strategy must support:

- Short-lived access credentials.
- Secure credential renewal.
- Credential revocation.
- Logout.
- Expiration handling.

The final decision between secure cookies and client-managed bearer tokens will be documented in the security model.

---

## AUTH-005 — Brute-Force Protection

The system must apply rate limits to:

- Registration.
- Login.
- Password reset.
- Token refresh.
- Email verification.

Repeated failed login attempts should trigger temporary restrictions.

---

## AUTH-006 — Password Reset

A user must be able to request a password reset.

Password reset tokens must:

- Expire.
- Be single-use.
- Be unpredictable.
- Not reveal whether an email exists.

---

## AUTH-007 — Account Status

Supported account statuses should include:

- Pending Verification.
- Active.
- Suspended.
- Disabled.
- Deletion Pending.

Suspended or disabled users must not start scans.

---

## AUTH-008 — Authorization

Every protected API endpoint must verify:

- Authentication.
- Account status.
- Role permissions.
- Resource ownership.
- Operation-specific authorization.

Resource ownership must be enforced by the backend, not only by the frontend.

---

# 7. Target Management Requirements

## TARGET-001 — Create Target

An authenticated user must be able to submit:

- Target name.
- Target URL.
- Optional description.

The URL must be validated before saving.

---

## TARGET-002 — URL Normalization

The system must normalize target URLs consistently.

Normalization must consider:

- Scheme casing.
- Hostname casing.
- Internationalized domain names.
- Default ports.
- Trailing path behavior.
- Fragment removal.
- Embedded credentials.
- Invalid control characters.

The normalized value must not silently expand the user's authorized scope.

---

## TARGET-003 — Supported Schemes

The initial version must support:

- HTTPS.
- HTTP only when explicitly allowed for testing.

The system must reject unsupported schemes, including:

- File URLs.
- FTP.
- Gopher.
- Data URLs.
- JavaScript URLs.
- Custom application schemes.

---

## TARGET-004 — Embedded Credentials

URLs containing embedded credentials must be rejected.

Example:

```text
https://username:password@example.com
```

---

## TARGET-005 — Resource Ownership

A user must be able to access only targets that they own.

Administrators may access targets only through explicitly authorized administrative endpoints.

---

## TARGET-006 — Target Status

A target should support:

- Pending Verification.
- Verified.
- Verification Expired.
- Disabled.
- Blocked.
- Deleted.

---

## TARGET-007 — Target Deletion

A user may request target deletion.

The system must define whether related scans and reports are:

- Deleted immediately.
- Soft deleted.
- Retained for a defined security period.
- Anonymized.

The final behavior will be specified in the data retention policy.

---

# 8. Target Verification Requirements

## VERIFY-001 — Verification Required

A target must be verified before any active scan can start.

Passive scanning before verification must be limited to checks approved by the security model.

---

## VERIFY-002 — Verification Methods

The planned verification methods are:

1. DNS TXT record.
2. Hosted verification file.
3. HTML meta tag.

Manual administrator approval may be added later.

---

## VERIFY-003 — Verification Token

The system must generate a unique, unpredictable verification token.

The token must:

- Belong to one target.
- Belong to one user.
- Expire after a defined period.
- Be replaceable.
- Be invalidated after target deletion.

---

## VERIFY-004 — DNS Verification

For DNS verification, the user will add a TXT record similar to:

```text
authorized-scanner-verification=<token>
```

The system must validate the exact approved record.

---

## VERIFY-005 — File Verification

For file verification, the user will place a generated file at an approved path.

Example:

```text
/.well-known/authorized-scanner-verification.txt
```

The content must match the issued token.

The verification request must still pass all SSRF protections.

---

## VERIFY-006 — HTML Meta Verification

For meta verification, the user will add an approved tag to the page.

Example:

```html
<meta
  name="authorized-scanner-verification"
  content="generated-token"
/>
```

The system must inspect only the permitted target page.

---

## VERIFY-007 — Verification Expiration

Target verification may expire after:

- A configured time period.
- A hostname change.
- A scope change.
- Repeated verification failure.
- Administrator action.
- Evidence that ownership may have changed.

---

# 9. Scan Scope Requirements

## SCOPE-001 — Explicit Scope

Every scan must use a stored scope.

A scan must not infer unlimited access from one verified URL.

---

## SCOPE-002 — Host Restrictions

The scope must define:

- Exact allowed hostname.
- Whether approved subdomains are allowed.
- Whether alternate ports are allowed.

Subdomains must not be included automatically unless explicitly authorized.

---

## SCOPE-003 — Path Restrictions

The user may define:

- Included paths.
- Excluded paths.

The scanner must not leave the approved paths.

---

## SCOPE-004 — Port Restrictions

The first version should permit only:

- Port 443 for HTTPS.
- Port 80 for HTTP when allowed.
- Explicit administrator-approved development ports.

Arbitrary port scanning is outside the initial scope.

---

## SCOPE-005 — Request Budget

Every scan profile must define a maximum request count.

The worker must stop when the budget is reached.

---

## SCOPE-006 — Time Budget

Every scan must have:

- Maximum total duration.
- Connection timeout.
- Read timeout.
- Per-check timeout.

---

## SCOPE-007 — Concurrency

Every scan profile must define maximum request concurrency.

The system must also enforce:

- Per-user concurrency.
- Per-target concurrency.
- Global worker concurrency.

---

# 10. SSRF Protection Requirements

## SSRF-001 — Destination Validation

Every outbound scanner request must pass destination validation.

Validation must occur:

- Before the initial request.
- After hostname resolution.
- Before following a redirect.
- After every redirect.
- When retrying a request.

---

## SSRF-002 — Blocked Address Categories

The scanner must reject destinations resolving to:

- Loopback addresses.
- Private addresses.
- Link-local addresses.
- Multicast addresses.
- Reserved addresses.
- Unspecified addresses.
- Broadcast addresses.
- Cloud metadata services.
- Internal-only hostnames.

The rules must support IPv4 and IPv6.

---

## SSRF-003 — Hostname Validation

The system must reject suspicious or invalid hostnames.

The validation process must account for:

- Alternative numeric IP representations.
- IPv6 notation.
- Encoded characters.
- Trailing dots.
- Mixed Unicode hostnames.
- DNS rebinding.
- Multiple DNS answers.

---

## SSRF-004 — Redirect Handling

Redirects must be disabled by default at the HTTP client level.

The application may follow a redirect only after validating the new destination.

A maximum redirect count must be enforced.

---

## SSRF-005 — DNS Rebinding Protection

The system must reduce DNS rebinding risk by:

- Resolving the host before connection.
- Validating all resolved addresses.
- Rejecting unsafe answers.
- Rechecking when required.
- Preventing a redirect from changing into an unsafe destination.

The final implementation method must be documented and tested.

---

## SSRF-006 — Response Size

The scanner must stream responses and stop reading when the configured maximum size is reached.

It must not download unlimited response bodies.

---

## SSRF-007 — Content Handling

The scanner must not automatically execute or render target content.

Downloaded content must be treated as untrusted data.

---

# 11. Scan Management Requirements

## SCAN-001 — Create Scan

An eligible user must be able to create a scan for:

- An owned target.
- An allowed scan profile.
- A valid stored scope.

The API must return a scan identifier without waiting for the scan to finish.

---

## SCAN-002 — Scan Status

Supported scan statuses should include:

- Queued.
- Validating.
- Running.
- Cancelling.
- Cancelled.
- Completed.
- Completed With Warnings.
- Failed.
- Expired.

---

## SCAN-003 — Progress

A running scan should expose:

- Progress percentage.
- Current stage.
- Completed checks.
- Total planned checks.
- Safe progress messages.
- Request count.
- Elapsed time.

Progress values must not falsely imply precision when the duration is unknown.

---

## SCAN-004 — Background Processing

Long-running scans must execute outside the web request process.

The planned implementation uses:

- Celery workers.
- Redis as the message broker.

The exact deployment configuration remains subject to review.

---

## SCAN-005 — Scan Cancellation

A user should be able to cancel an eligible scan.

Cancellation must:

- Record who requested it.
- Update the scan status.
- Stop new checks.
- Attempt to terminate outstanding safe operations.
- Preserve completed findings.
- Record whether cancellation fully succeeded.

---

## SCAN-006 — Duplicate Scans

The system should prevent accidental repeated scan submissions.

Possible methods include:

- Idempotency keys.
- Temporary duplicate detection.
- Button disabling.
- Backend request locking.

The backend must remain the final authority.

---

## SCAN-007 — Failure Handling

A failed scan must record:

- Safe failure category.
- Failure timestamp.
- Last completed stage.
- Whether retry is allowed.
- A user-readable error.
- An internal diagnostic reference.

Internal stack traces must not be exposed to normal users.

---

## SCAN-008 — Retries

Automatic retries must be limited.

The system must not repeatedly retry:

- Authorization failures.
- Invalid targets.
- Scope violations.
- Permanently blocked destinations.
- User cancellations.

---

# 12. Passive Scanner Requirements

## PASSIVE-001 — Default Mode

Passive scanning will be the first scanner mode implemented.

It must avoid destructive behavior.

---

## PASSIVE-002 — HTTP Security Headers

The passive scanner may inspect headers such as:

- Content-Security-Policy.
- Strict-Transport-Security.
- X-Content-Type-Options.
- Referrer-Policy.
- Permissions-Policy.
- Cross-Origin policies.
- Frame protection configuration.

A missing header must be interpreted in context.

A missing header is not automatically a critical vulnerability.

---

## PASSIVE-003 — HTTPS

The scanner may identify:

- HTTP usage.
- HTTPS availability.
- Redirect from HTTP to HTTPS.
- Redirect loops.
- Mixed redirect behavior.

---

## PASSIVE-004 — TLS Certificate

The scanner may inspect:

- Certificate validity.
- Expiration date.
- Hostname matching.
- Issuer metadata.
- Certificate chain errors.

Full TLS configuration analysis may require a reviewed external library or service.

---

## PASSIVE-005 — Cookie Attributes

The scanner may inspect returned cookies for:

- Secure.
- HttpOnly.
- SameSite.

The system must avoid storing complete cookie values.

---

## PASSIVE-006 — Server Metadata

The scanner may report unnecessarily exposed server metadata as informational or low-confidence findings.

Metadata alone must not be treated as proof of exploitability.

---

## PASSIVE-007 — Redirect Analysis

The scanner may identify:

- Excessive redirects.
- Redirect loops.
- Redirects outside approved scope.
- HTTPS downgrade redirects.

External redirect destinations must not be automatically visited unless authorized and validated.

---

## PASSIVE-008 — Safe Public Files

The scanner may check a small, reviewed list of public resources.

The existence of a resource such as `robots.txt` must not automatically be labeled a vulnerability.

A finding must consider:

- Resource purpose.
- Content type.
- Sensitive content evidence.
- Access context.
- Confidence.

---

# 13. Active Scanner Requirements

## ACTIVE-001 — Delayed Implementation

Active scanning must not be implemented until the following are complete:

- Authentication.
- Permissions.
- Target verification.
- Scope enforcement.
- SSRF protection.
- Rate limiting.
- Audit logging.
- Passive scanner.
- Automated security tests.

---

## ACTIVE-002 — Explicit Confirmation

Before each active scan, the user must confirm that:

- They own the target or have authorization.
- The selected scope is correct.
- The scan may send test inputs.
- The scan must not be used against third parties.

---

## ACTIVE-003 — Safe Checks

Active checks must:

- Be reviewed individually.
- Avoid destructive payloads.
- Avoid data modification.
- Avoid persistence.
- Avoid authentication bypass.
- Respect request budgets.
- Respect scope.
- Stop safely.

---

## ACTIVE-004 — Prohibited Capabilities

The initial active scanner must not include:

- Password attacks.
- Credential stuffing.
- Denial-of-service testing.
- File deletion.
- Database modification.
- Command execution attempts with destructive effects.
- Malware upload.
- Persistence.
- Security control evasion.
- Stealth scanning.
- Unrestricted crawling.

---

# 14. Finding Requirements

## FINDING-001 — Finding Structure

Every finding must contain:

- Title.
- Category.
- Severity.
- Confidence.
- Validation status.
- Description.
- Impact.
- Recommendation.
- Affected location.
- Evidence summary.
- Detector version.
- Detection timestamp.

---

## FINDING-002 — Severity Values

The system must use canonical lowercase database values:

```text
critical
high
medium
low
informational
```

The frontend may display capitalized labels.

---

## FINDING-003 — Confidence Values

The system must use:

```text
high
medium
low
```

---

## FINDING-004 — Validation Status Values

The system must support:

```text
confirmed
likely
potential
informational
passed
inconclusive
error
```

---

## FINDING-005 — False Positive Handling

Users should be able to mark a finding as:

- Accepted.
- False Positive.
- Remediated.
- Risk Accepted.
- Needs Review.

The original scanner result must remain available for audit purposes.

---

## FINDING-006 — Deduplication

The system should identify duplicate findings within the same scan.

The deduplication key may use:

- Detector identifier.
- Category.
- Affected location.
- Relevant evidence fingerprint.

---

## FINDING-007 — Safe Evidence

Evidence must be minimized and sanitized.

The system must redact:

- Authorization headers.
- Cookies.
- Tokens.
- Password-like values.
- API keys.
- Personal information when unnecessary.

---

# 15. Report Requirements

## REPORT-001 — Report Generation

A user must be able to generate a report for an eligible completed scan.

---

## REPORT-002 — Report Sections

The report should include:

1. Cover page.
2. Authorization notice.
3. Target information.
4. Scan scope.
5. Scan methodology.
6. Executive summary.
7. Risk summary.
8. Finding statistics.
9. Detailed findings.
10. Remediation recommendations.
11. Scanner limitations.
12. Report generation information.

---

## REPORT-003 — Report Security

A report must be accessible only to:

- Its owner.
- An authorized administrator.
- A person using an approved temporary download mechanism.

Report URLs must not expose direct public storage paths.

---

## REPORT-004 — Report Integrity

The system should store a checksum for generated report files.

---

## REPORT-005 — Report Regeneration

When findings change status, the system must define whether:

- The existing report remains immutable.
- A new report version is generated.

Versioned reports are preferred.

---

# 16. Dashboard Requirements

## DASH-001 — Summary

The dashboard should display:

- Number of targets.
- Number of verified targets.
- Number of scans.
- Running scans.
- Completed scans.
- Failed scans.
- Findings by severity.
- Recent scan activity.

---

## DASH-002 — Data Isolation

Dashboard statistics must include only the current user's data unless the user is an administrator using an administrative dashboard.

---

## DASH-003 — Empty States

The interface must provide useful empty states when the user has:

- No targets.
- No verified targets.
- No scans.
- No findings.
- No reports.

---

# 17. Notification Requirements

The initial version may support in-application notifications.

Possible events:

- Target verified.
- Target verification failed.
- Scan started.
- Scan completed.
- Scan failed.
- Report generated.
- Account suspended.

Email notifications will be evaluated as an external service later.

---

# 18. Audit Requirements

## AUDIT-001 — Required Events

The system must audit:

- Registration.
- Successful login.
- Important failed login events.
- Password changes.
- Target creation.
- Verification attempts.
- Scope changes.
- Scan creation.
- Active scan confirmation.
- Scan cancellation.
- Report generation.
- Report download.
- Administrative actions.

---

## AUDIT-002 — Audit Protection

Normal users must not modify audit records.

Audit records should be append-only at the application level.

---

## AUDIT-003 — Sensitive Data

Audit records must not contain:

- Plain-text passwords.
- API keys.
- Access tokens.
- Refresh tokens.
- Full authorization headers.
- Full cookie values.

---

# 19. API Requirements

## API-001 — API Style

The backend will expose a versioned REST API.

Proposed base path:

```text
/api/v1/
```

---

## API-002 — Data Format

JSON will be used for normal request and response bodies.

File downloads may use binary responses or protected temporary links.

---

## API-003 — Error Format

API errors should follow a consistent structure.

Proposed shape:

```json
{
  "error": {
    "code": "target_not_verified",
    "message": "The target must be verified before this scan profile can run.",
    "details": {},
    "request_id": "generated-request-id"
  }
}
```

---

## API-004 — Pagination

List endpoints must support pagination.

---

## API-005 — Filtering

Relevant endpoints should support safe filters such as:

- Status.
- Severity.
- Target.
- Date range.
- Validation status.

---

## API-006 — Ordering

Relevant endpoints may support approved ordering fields.

Arbitrary database field ordering must not be exposed.

---

## API-007 — Rate Limiting

Rate limits must be applied to:

- Authentication endpoints.
- Target verification.
- Scan creation.
- Report generation.
- Resource-intensive endpoints.

---

## API-008 — Request Identification

Each API request should have a unique request identifier for diagnostics and audit correlation.

---

# 20. Frontend Requirements

## UI-001 — Technology

The proposed frontend stack is:

- React.
- TypeScript.
- Vite.
- Tailwind CSS.
- React Router.
- TanStack Query.

Final versions will be selected during repository setup.

---

## UI-002 — Main Pages

The initial frontend should include:

- Landing page.
- Registration page.
- Login page.
- Password reset pages.
- Dashboard.
- Target list.
- Add target page.
- Target verification page.
- Target details page.
- Scan creation page.
- Scan progress page.
- Scan results page.
- Finding details.
- Reports page.
- Profile settings.
- Administrator pages.

---

## UI-003 — Responsive Design

The interface must support:

- Desktop.
- Tablet.
- Mobile.

Critical actions must remain usable without horizontal scrolling.

---

## UI-004 — Accessibility

The interface should follow accessibility best practices, including:

- Keyboard navigation.
- Visible focus states.
- Form labels.
- Accessible error messages.
- Sufficient contrast.
- Semantic HTML.
- Screen-reader-friendly status updates.

---

## UI-005 — Loading and Errors

Every asynchronous interface must support:

- Loading state.
- Empty state.
- Success state.
- Validation error.
- Permission error.
- Network error.
- Server error.
- Retry behavior when appropriate.

---

## UI-006 — Security Presentation

The UI must not claim that:

- A target is completely secure.
- Every finding is confirmed.
- A clean scan replaces professional testing.

---

# 21. Non-Functional Requirements

## NFR-001 — Security

Security is a primary requirement.

The platform must use:

- Secure authentication.
- Backend authorization.
- Input validation.
- Output encoding.
- CSRF protection where applicable.
- Secure headers.
- HTTPS in production.
- Secret management.
- Safe logging.
- Dependency review.
- Rate limiting.
- Audit logging.

---

## NFR-002 — Performance

Normal API requests should remain responsive while scans run.

Long-running operations must use background workers.

---

## NFR-003 — Reliability

The system should handle:

- Worker restarts.
- Redis interruptions.
- Database interruptions.
- Target timeouts.
- Invalid responses.
- Partial scan completion.
- Report generation failure.

---

## NFR-004 — Scalability

The initial architecture may be a modular monolith.

Scanner execution must remain separated sufficiently to allow future scaling.

---

## NFR-005 — Maintainability

The codebase must include:

- Clear modules.
- Type hints.
- Automated formatting.
- Linting.
- Tests.
- Documentation.
- Consistent naming.
- Controlled dependencies.

---

## NFR-006 — Observability

The application should provide:

- Structured logs.
- Request identifiers.
- Worker task identifiers.
- Error tracking.
- Health checks.
- Scan metrics.
- Safe audit records.

---

## NFR-007 — Portability

The application should support:

- Local development.
- Test environment.
- Production environment.
- Environment-based configuration.

---

## NFR-008 — Cost Awareness

The project should prefer free or low-cost services during development.

However:

- Free availability must not be assumed permanently.
- Service limits must be documented.
- Replacement plans must be recorded.
- Core functionality should avoid unnecessary vendor lock-in.

---

# 22. Secret Management Requirements

## SECRET-001 — Repository Protection

Real secrets must never be committed.

---

## SECRET-002 — Local Development

Local secrets must be stored in uncommitted environment files.

---

## SECRET-003 — Example File

The repository must include:

```text
.env.example
```

It must contain variable names and safe placeholder values only.

---

## SECRET-004 — Production

Production secrets must be stored using the deployment provider's secret or environment variable system.

---

## SECRET-005 — Rotation

Any exposed secret must be:

1. Revoked.
2. Replaced.
3. Removed from active configuration.
4. Investigated.
5. Documented as a security event.

Removing a secret from the latest Git commit is not sufficient if it remains in Git history.

---

# 23. Testing Requirements

## TEST-001 — Backend Unit Tests

Tests must cover:

- Models.
- Validation.
- Permissions.
- Services.
- Scanner detectors.
- Report logic.
- Secret-safe logging.

---

## TEST-002 — API Tests

Tests must cover:

- Authentication.
- Ownership isolation.
- Target creation.
- Verification.
- Scan creation.
- Scan access.
- Findings.
- Reports.
- Administrative permissions.

---

## TEST-003 — SSRF Tests

SSRF tests must include:

- Loopback IPv4.
- Loopback IPv6.
- Private IPv4.
- Private IPv6.
- Link-local addresses.
- Metadata services.
- Redirects to private addresses.
- Hostnames with multiple DNS results.
- Unsupported ports.
- Embedded credentials.
- Encoded host tricks.
- Excessive redirects.
- Oversized responses.

---

## TEST-004 — Scanner Tests

Scanner tests must use:

- Mocked HTTP responses.
- Controlled local test fixtures.
- Approved intentionally vulnerable local applications when required.

Automated tests must not scan arbitrary public systems.

---

## TEST-005 — Frontend Tests

Frontend tests should cover:

- Forms.
- Validation.
- Protected routes.
- Loading states.
- Error states.
- Target workflows.
- Scan workflows.
- Finding display.
- Report actions.

---

## TEST-006 — End-to-End Tests

End-to-end tests should cover the complete safe workflow:

1. Register.
2. Login.
3. Add controlled target.
4. Verify target.
5. Start passive scan.
6. View progress.
7. Review findings.
8. Generate report.
9. Download report.

---

## TEST-007 — Continuous Integration

The repository should run automated checks for pull requests and protected branches.

Planned checks:

- Backend formatting.
- Backend linting.
- Backend tests.
- Frontend formatting.
- Frontend linting.
- Frontend tests.
- Frontend production build.
- Secret scanning.
- Dependency review.

---

# 24. Data Retention Requirements

The final retention policy is still pending.

It must define retention periods for:

- User accounts.
- Targets.
- Verification records.
- Scans.
- Scan events.
- Findings.
- Evidence.
- Reports.
- Audit logs.

Users must be informed when some security records cannot be deleted immediately.

---

# 25. Important Edge Cases

The system must handle:

- A target URL changing after verification.
- A domain changing ownership.
- DNS resolution returning multiple addresses.
- DNS changing during a scan.
- Redirects outside scope.
- Redirects from HTTPS to HTTP.
- Extremely large responses.
- Slow responses.
- Invalid TLS certificates.
- Expired certificates.
- Worker termination.
- Duplicate Celery delivery.
- User cancellation during a request.
- User suspension during a scan.
- Target deletion during a scan.
- Scope modification during a scan.
- Report generation failure.
- Redis unavailability.
- Database transaction failure.
- Findings produced after cancellation.
- Simultaneous scans against one target.
- A scan completing with partial errors.

---

# 26. Initial Acceptance Criteria

The planning phase will be accepted when:

- The Project Charter exists.
- This requirements document exists.
- The architecture document is complete.
- The security model is complete.
- The database schema is defined.
- The API specification is defined.
- The testing strategy is defined.
- External services are documented.
- Major technical decisions are recorded.
- No production scanner code has been implemented prematurely.

---

# 27. Requirement Priorities

Requirements will be classified as:

- **P0:** Required for a safe usable release.
- **P1:** Required for the intended first complete version.
- **P2:** Valuable enhancement.
- **P3:** Future consideration.

The detailed requirement traceability table will be created after the architecture and security review.

---

# 28. Open Decisions

The following decisions remain open:

1. Final authentication credential storage strategy.
2. Email verification provider.
3. Password reset email provider.
4. Target verification expiration period.
5. Scan quotas.
6. Report storage provider.
7. Report expiration policy.
8. Audit retention period.
9. Exact passive detector list.
10. Exact authorized active detector list.
11. Live progress using polling, SSE, or WebSocket.
12. Hosting providers.
13. Monitoring provider.
14. Error tracking provider.
15. Terms of use wording.
16. Privacy policy requirements.
17. Account deletion workflow.
18. Supported languages.
19. Final UI design system.
20. Final project branding.

---

# 29. Next Document

The next planning document will be:

```text
docs/SECURITY_MODEL.md
```

It will define:

- Assets.
- Trust boundaries.
- Threat actors.
- Threat scenarios.
- Abuse cases.
- SSRF defenses.
- Authentication security.
- Authorization security.
- Secret management.
- Logging security.
- Worker security.
- Storage security.
- Deployment security.
- Incident response.
