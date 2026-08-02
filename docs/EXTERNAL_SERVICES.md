# Authorized Web Security Scanner

## External Services and Dependencies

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
- `docs/TEST_STRATEGY.md`

---

# 1. Purpose

This document defines how external services, hosted platforms, APIs, open-source repositories, and third-party dependencies will be evaluated and approved for the Authorized Web Security Scanner.

It records:

- Why each external service may be needed.
- Whether the service is essential or optional.
- What data is shared with the service.
- Whether an API key or credential is required.
- Security and privacy risks.
- Free-tier and pricing risks.
- Rate limits.
- Failure behavior.
- Vendor lock-in.
- Replacement strategy.
- Approval status.

No external service will be added only because it is free.

Every service must provide a clear technical or operational benefit.

---

# 2. Core Principle

The core application must remain functional without an artificial-intelligence API.

The production application does not require:

```text
OpenAI API
Anthropic API
Gemini API
AI model API
```

Codex, ChatGPT, Claude, and similar tools may assist during development, but they are not production runtime dependencies.

No AI-provider API key is required for the first version of the application.

---

# 3. External Service Categories

The project may require external services in the following categories:

1. Source-code hosting.
2. Frontend hosting.
3. Backend hosting.
4. Background-worker hosting.
5. PostgreSQL hosting.
6. Redis hosting.
7. Private report storage.
8. Transactional email.
9. Error tracking.
10. Application monitoring.
11. Uptime monitoring.
12. Domain and DNS management.
13. Continuous integration.
14. Dependency and secret scanning.

Each category must be evaluated independently.

---

# 4. Service Classification

Each service will be classified as one of the following:

```text
required
optional
development_only
future
rejected
```

## Required

The deployed application cannot provide an approved core feature without the service or an equivalent replacement.

## Optional

The application remains functional when the service is unavailable.

## Development Only

The service is used to build, test, review, or manage the project but is not required by application users.

## Future

The service may be considered in a later version.

## Rejected

The service was reviewed and intentionally excluded.

---

# 5. Approval Status

Every candidate service will use one of these statuses:

```text
not_reviewed
under_review
approved_for_development
approved_for_staging
approved_for_production
rejected
deprecated
```

A service must not be treated as production approved merely because an account was created successfully.

---

# 6. Current Service Inventory

| Category | Current Selection | Classification | Approval Status |
|---|---|---|---|
| Source-code hosting | GitHub | Development only | Approved for development |
| Continuous integration | GitHub Actions candidate | Development only | Not reviewed |
| Frontend hosting | TBD | Required for deployment | Not reviewed |
| Backend hosting | TBD | Required for deployment | Not reviewed |
| Worker hosting | TBD | Required for deployment | Not reviewed |
| PostgreSQL hosting | TBD | Required for deployment | Not reviewed |
| Redis hosting | TBD | Required for asynchronous processing | Not reviewed |
| Private report storage | TBD | Required for production reports | Not reviewed |
| Transactional email | TBD | Required for account workflows | Not reviewed |
| Error tracking | TBD | Optional | Not reviewed |
| Uptime monitoring | TBD | Optional | Not reviewed |
| AI API | None | Not required | Rejected for core runtime |
| External vulnerability API | None | Not required initially | Not reviewed |

The table must be updated when a service is evaluated.

---

# 7. Current Confirmed Service

## 7.1 GitHub

Purpose:

- Private source-code repository.
- Version control.
- Commit history.
- Pull requests.
- Issue tracking.
- Security alerts.
- Future continuous integration.

Repository:

```text
authorized-web-security-scanner
```

Current repository visibility:

```text
Private
```

Secrets must not be stored in:

- Source files.
- Commit messages.
- Pull-request descriptions.
- Issues.
- Wiki pages.
- Git history.
- GitHub Actions files.

Deployment credentials used by GitHub Actions must be stored using GitHub encrypted secrets.

Approval:

```text
approved_for_development
```

---

# 8. Candidate Hosting Categories

The following provider names are examples for future evaluation and are not approved selections.

## 8.1 Frontend Hosting Candidates

Potential candidates may include:

```text
Vercel
Cloudflare Pages
Netlify
Static hosting provided by another approved platform
```

Required capabilities:

- React and Vite deployment.
- HTTPS.
- Environment-specific public configuration.
- Custom domain support.
- Deployment previews.
- Secure build process.
- Rollback support.
- No requirement to expose backend secrets.

Frontend hosting receives only public frontend configuration.

Any variable bundled into frontend JavaScript must be treated as public.

---

## 8.2 Backend and Worker Hosting Candidates

Potential candidates may include:

```text
Render
Railway
Fly.io
A managed container platform
A virtual private server
```

Required capabilities:

- Python and Django support.
- Long-running web process.
- Separate Celery worker process.
- Secure environment variables.
- Private or restricted database connectivity.
- Redis connectivity.
- HTTPS termination.
- Health checks.
- Deployment logs.
- Worker restart behavior.
- Resource limits.

A provider that supports only short-lived serverless functions may not be suitable for scanner workers.

---

## 8.3 PostgreSQL Hosting Candidates

Potential candidates may include:

```text
Neon
Supabase PostgreSQL
Provider-managed PostgreSQL
Independent managed PostgreSQL
```

Required capabilities:

- Supported PostgreSQL version.
- Encrypted connections.
- Strong credentials.
- Backups.
- Recovery options.
- Restricted network access.
- Migration support.
- Database size suitable for scans and audit records.
- Clear connection limits.
- Separate development, staging, and production databases.

The application must not use a database-owner credential for normal runtime operation.

---

## 8.4 Redis Hosting Candidates

Potential candidates may include:

```text
Upstash
Redis Cloud
Provider-managed Redis
Self-hosted Redis
```

Required capabilities:

- Celery compatibility.
- Authentication.
- Encrypted transport where supported.
- Expiring keys.
- Queue workload support.
- Connection limits suitable for workers.
- Clear data-retention behavior.
- Separate environments.

Redis is not the authoritative source of permanent application data.

---

## 8.5 Private Report Storage Candidates

Potential candidates may include:

```text
Amazon S3-compatible storage
Cloudflare R2
Supabase Storage
Provider-managed object storage
```

Required capabilities:

- Private buckets or containers.
- No public access by default.
- Server-side upload.
- Authorized download.
- File deletion.
- File-size limits.
- Checksums.
- Retention or lifecycle rules.
- Separate environments.
- Short-lived signed links if introduced later.

The first version may stream report downloads through the authorized backend.

Local worker storage is permitted only for development.

---

# 9. Transactional Email

Transactional email may be required for:

- Email verification.
- Password reset.
- Security notifications.
- Account-status notifications.

Potential candidates may include:

```text
Resend
Brevo
Postmark
Amazon SES
Another approved transactional email provider
```

The provider must support:

- Verified sender domain.
- Secure API authentication.
- Delivery-status handling.
- Rate limits.
- Test or sandbox mode.
- Safe failure handling.
- Minimal data collection.
- Suppression and bounce handling.

The system must not send:

- Passwords.
- Access tokens.
- Refresh tokens.
- Complete scan findings.
- Sensitive report content.
- Internal errors.

Email verification and reset links must contain short-lived single-use credentials.

---

# 10. Error Tracking and Monitoring

An optional error-tracking service may receive:

- Application error category.
- Safe stack trace.
- Request identifier.
- Application version.
- Environment.
- Safe user identifier.
- Worker task identifier.

It must not receive:

- Passwords.
- Tokens.
- Cookies.
- Authorization headers.
- Verification values.
- Full target responses.
- Report files.
- Database URLs.
- Redis URLs.
- API keys.

Potential candidates may include:

```text
Sentry
Provider-native error monitoring
Self-hosted monitoring
```

Error tracking is optional.

The application must continue operating when the monitoring provider is unavailable.

---

# 11. Uptime Monitoring

An optional uptime-monitoring service may check only safe public endpoints such as:

```text
/health/live/
```

It must not receive:

- Authentication credentials.
- Internal readiness details.
- Database information.
- Redis information.
- Private system status.
- Administrative data.

The detailed readiness endpoint may require restricted access.

---

# 12. External DNS Services

Target verification may use DNS TXT records.

The initial implementation should use a reviewed DNS resolver library or operating-system resolver.

An external DNS API is not required initially.

If an external DNS service is introduced, it must be reviewed for:

- DNS privacy.
- Query logging.
- Authentication.
- Availability.
- Response validation.
- DNSSEC behavior where relevant.
- Rate limits.
- Failure behavior.
- Resolver manipulation risk.

DNS responses must never be treated as permanent authorization.

---

# 13. External TLS Analysis Services

The initial TLS detector should prefer local reviewed libraries.

An external TLS-analysis API is not required for the first version.

Reasons include:

- Target information would be shared with another provider.
- Free-tier limits may prevent reliable scans.
- Availability would become an external dependency.
- Results may not match the exact scanner connection path.
- Privacy and authorization become more complex.

An external TLS service may be considered later only after review.

---

# 14. External Vulnerability APIs

The scanner will not initially send targets or findings to an external vulnerability-scanning API.

External APIs must not be used to bypass the project's own:

- Target verification.
- Scope enforcement.
- SSRF protection.
- Request limits.
- Authorization records.
- Audit requirements.

Any future external scanner integration must prove that:

- The provider permits the intended use.
- The target owner authorized data sharing.
- Scan scope can be enforced.
- Results can be linked to the correct target.
- Sensitive evidence is protected.
- Deletion and retention are supported.
- The provider does not reuse target data unexpectedly.

---

# 15. Open-Source Repository Evaluation

A GitHub repository must not be copied directly into the project without review.

Every repository must be evaluated for:

- Official or trusted source.
- License.
- Last meaningful maintenance.
- Open security issues.
- Known vulnerabilities.
- Dependency health.
- Code quality.
- Test coverage.
- Documentation.
- Compatibility with the architecture.
- Network behavior.
- Filesystem behavior.
- Secret handling.
- Whether it performs active or destructive actions.
- Whether it allows centralized Safe Transport Gateway enforcement.

Repositories that create target-facing network clients inside detectors must be adapted or rejected.

---

# 16. License Review

Every dependency or repository must have a known license.

The review must record:

```text
license_name
license_file
copyright_notice_requirements
redistribution_requirements
source_disclosure_requirements
commercial_use_status
modification_status
```

A dependency without a clear license should not be included.

Legal conclusions should be confirmed separately when the project approaches public or commercial release.

---

# 17. Dependency Approval Requirements

Before a dependency is added, the developer or coding agent must record:

1. What problem it solves.
2. Why built-in platform functionality is insufficient.
3. Whether the dependency runs in production.
4. Its license.
5. Its maintenance status.
6. Known security concerns.
7. Its important transitive dependencies.
8. How it will be tested.
9. How it can be replaced.
10. What data it accesses.

A dependency must not be added merely to save a small amount of code.

---

# 18. Free-Tier Evaluation

A service described as free must still be reviewed.

The review must record:

```text
free_tier_available
free_tier_limit
billing_information_required
automatic_charging_behavior
usage_alerts
rate_limits
storage_limits
bandwidth_limits
sleep_or_suspension_behavior
commercial_use_restrictions
expiration_or_trial_period
```

Free-tier limits must be verified using official provider documentation at the time of selection.

Free tiers may change.

The architecture must not assume permanent free availability.

---

# 19. Pricing Risk

Every production service must have:

- A documented free or paid limit.
- Usage alerts where available.
- A monthly spending limit where available.
- A response plan for exceeded limits.
- A replacement option.
- An owner responsible for reviewing billing.

The application must fail safely when a service limit is reached.

---

# 20. API-Key Rules

API keys and external credentials must never be committed to Git.

Real values may exist only in:

- Local uncommitted `.env` files.
- GitHub encrypted secrets.
- Hosting-provider environment variables.
- Approved secret-management systems.

The repository will contain variable names only.

Example:

```env
EMAIL_PROVIDER_API_KEY=
REPORT_STORAGE_ACCESS_KEY=
REPORT_STORAGE_SECRET_KEY=
ERROR_TRACKING_DSN=
```

---

# 21. API-Key Classification

External credentials should be classified as:

```text
public_configuration
server_secret
deployment_secret
administrative_secret
```

## Public Configuration

May be delivered to the browser.

It must not grant privileged access.

## Server Secret

Available only to backend or worker processes.

## Deployment Secret

Used only by CI/CD or hosting systems.

## Administrative Secret

Used only for restricted infrastructure administration.

Administrative secrets must not be available to normal application processes.

---

# 22. Secret Rotation

When an external credential is exposed:

1. Revoke the credential.
2. Generate a replacement.
3. Update authorized environments.
4. Remove use of the old credential.
5. Review provider access logs.
6. Review project logs and Git history.
7. Document the incident.
8. Add a prevention or regression control.

Deleting the credential from the latest commit is not sufficient when it remains in Git history.

---

# 23. Data-Sharing Review

Every external service must document the exact data shared with it.

Possible data categories:

```text
user_identity
email_address
target_hostname
target_url
scan_metadata
finding_metadata
report_file
application_error
network_address
user_agent
```

The project should share the minimum data required.

No provider should receive complete scan findings unless the integration explicitly requires it and has been approved.

---

# 24. Data Residency and Privacy

Before production approval, the project should review:

- Provider data locations.
- Retention behavior.
- Backup behavior.
- Subprocessors.
- Account-deletion support.
- Log retention.
- Export support.
- Privacy policy.
- Security documentation.

The project must avoid making unsupported guarantees about data residency or privacy.

---

# 25. External Service Failure Rules

Every integration must define safe behavior when unavailable.

## Email Failure

- Account records remain valid.
- Delivery failure is recorded safely.
- Controlled retry may occur.
- The API does not claim successful delivery when it is unknown.

## Report Storage Failure

- Scan findings remain available.
- Report status becomes failed.
- A safe retry may be offered.
- The scan must not become failed.

## Monitoring Failure

- Core application operations continue.
- Local structured logs remain available.
- No user request should fail only because monitoring failed.

## Database Failure

- Operations fail safely.
- No false success is returned.
- Transactions protect consistency.

## Redis Failure

- The API must not claim that a task was queued.
- Permanent state remains in PostgreSQL.
- Recovery must not duplicate execution.

---

# 26. Timeouts and Retries

Every external integration must define:

- Connection timeout.
- Read timeout.
- Total timeout.
- Retry count.
- Retry delay.
- Retryable failures.
- Non-retryable failures.
- Idempotency behavior.

Retries must be bounded.

Authentication, authorization, validation, and policy failures must not be retried automatically.

---

# 27. Vendor Lock-In Control

The project should use internal interfaces around important external services.

Examples:

```text
EmailService
ReportStorage
ErrorReporter
TaskBrokerConfiguration
```

Application business logic should not depend directly on one provider's SDK where a small abstraction is practical.

Provider-specific code should remain inside infrastructure modules.

---

# 28. Replacement Strategy

Each approved service must identify at least one replacement path.

Example:

| Category | Primary Provider | Replacement Strategy |
|---|---|---|
| Email | TBD | Implement another `EmailService` adapter |
| Report storage | TBD | Use another S3-compatible or private storage adapter |
| PostgreSQL | TBD | Export and restore to another managed PostgreSQL provider |
| Redis | TBD | Update broker configuration and test Celery compatibility |
| Monitoring | TBD | Disable optional adapter or switch provider |
| Frontend hosting | TBD | Deploy generated static files to another host |

---

# 29. Service-Specific Documentation

Each approved production service should eventually include:

- Account owner.
- Service purpose.
- Provider dashboard location.
- Environment names.
- Required environment variables.
- Setup instructions.
- Rotation instructions.
- Failure procedure.
- Backup or export procedure.
- Deletion procedure.
- Cost-monitoring procedure.

Secrets themselves must not appear in the documentation.

---

# 30. Environment Variables

The final `.env.example` may include variables such as:

```env
# Django
DJANGO_SECRET_KEY=
DJANGO_DEBUG=
DJANGO_ALLOWED_HOSTS=

# Database
DATABASE_URL=

# Redis and Celery
REDIS_URL=
CELERY_BROKER_URL=

# Frontend
FRONTEND_ORIGIN=

# Email
EMAIL_BACKEND=
EMAIL_FROM_ADDRESS=
EMAIL_PROVIDER_API_KEY=

# Report storage
REPORT_STORAGE_BACKEND=
REPORT_STORAGE_BUCKET=
REPORT_STORAGE_ENDPOINT=
REPORT_STORAGE_ACCESS_KEY=
REPORT_STORAGE_SECRET_KEY=

# Monitoring
ERROR_TRACKING_DSN=
```

Only placeholder values belong in `.env.example`.

The final names will be confirmed during repository setup.

---

# 31. AI Development Tools

AI coding agents may be used for:

- Planning.
- Documentation.
- Code generation.
- Code review.
- Test drafting.
- Refactoring suggestions.
- Explaining errors.

AI coding agents must not:

- Receive production secrets.
- Receive private user data.
- Receive production reports.
- Claim tests passed without execution.
- Bypass repository rules.
- Add unreviewed dependencies.
- enable active scanning before security gates pass.
- become hidden production dependencies.

All AI-generated changes require:

- Diff review.
- Test execution.
- Security review when applicable.
- A clear commit.

---

# 32. Service Evaluation Template

Use the following template when reviewing a service:

```markdown
## Service Name

### Purpose

Describe why the service is needed.

### Classification

required | optional | development_only | future | rejected

### Approval Status

not_reviewed | under_review | approved_for_development |
approved_for_staging | approved_for_production | rejected

### Official Source

Record the official documentation source.

### Data Shared

List the exact data sent to the provider.

### Credentials

List required environment-variable names without values.

### Free Tier

Record the verified current free-tier limits.

### Paid Pricing Risk

Describe possible charges and spending controls.

### Rate Limits

Record relevant request, storage, and bandwidth limits.

### Security

Describe authentication, encryption, permissions, and known risks.

### Privacy

Describe retention, location, and deletion concerns.

### Failure Behavior

Describe how the application behaves when unavailable.

### Vendor Lock-In

Describe provider-specific dependencies.

### Replacement

Describe how the provider can be replaced.

### Decision

approved | rejected | pending

### Review Date

YYYY-MM-DD
```

---

# 33. Rejected Approaches

The following approaches are rejected for the initial version:

1. Requiring an AI API for core scanner operation.
2. Sending targets automatically to external scanning providers.
3. Storing reports in a public bucket.
4. Committing API keys to GitHub.
5. Using production secrets in local development.
6. Depending on temporary worker storage for production reports.
7. Adding dependencies without license review.
8. Copying scanner code from unreviewed repositories.
9. Allowing external libraries to bypass the Safe Transport Gateway.
10. Assuming a free tier will remain free permanently.
11. Treating a provider account as production approval.
12. Making core requests fail because optional monitoring is unavailable.

---

# 34. Accepted External-Service Decisions

1. GitHub is approved for private source-code hosting.
2. GitHub Actions remains a candidate for continuous integration.
3. Hosting providers remain undecided.
4. Database and Redis providers remain undecided.
5. Report storage remains undecided.
6. Email provider remains undecided.
7. Monitoring provider remains optional and undecided.
8. The first version requires no AI-provider API key.
9. The first version requires no external vulnerability-scanning API.
10. TLS checks should initially use reviewed local libraries.
11. DNS verification should initially avoid a required external DNS API.
12. Reports must use private storage in production.
13. Every service must have bounded timeouts.
14. Every service must define failure behavior.
15. Every production service must have a replacement strategy.
16. Free-tier claims must be verified using official documentation when the provider is selected.
17. External services must receive the minimum necessary data.
18. All real credentials remain outside the repository.
19. Optional-service failure must not disable core application behavior.
20. External repositories require security and license review.

---

# 35. Pending Service Decisions

The following decisions remain open:

1. Frontend hosting provider.
2. Backend hosting provider.
3. Celery worker hosting provider.
4. PostgreSQL provider.
5. Redis provider.
6. Private report-storage provider.
7. Transactional-email provider.
8. Error-tracking provider.
9. Uptime-monitoring provider.
10. Domain provider.
11. DNS provider.
12. Backup provider.
13. Exact CI configuration.
14. Exact monthly budget.
15. Required spending alerts.
16. Data-retention settings for each provider.
17. Whether staging will always remain deployed.
18. Whether signed report links are introduced later.
19. Whether an external TLS-analysis provider is ever needed.
20. Whether any AI-powered remediation feature is considered in a future version.

---

# 36. Acceptance Criteria

This document is accepted when:

- External service categories are identified.
- Service classifications are defined.
- Approval statuses are defined.
- GitHub usage is documented.
- Hosting categories are documented.
- Database and Redis requirements are documented.
- Report-storage requirements are documented.
- Email requirements are documented.
- Monitoring requirements are documented.
- AI APIs are confirmed as unnecessary for core runtime.
- API-key rules are documented.
- Free-tier evaluation is documented.
- Privacy and data-sharing reviews are documented.
- Failure behavior is documented.
- Vendor lock-in controls are documented.
- Replacement strategies are documented.
- Repository and license review rules are documented.
- Accepted and pending decisions are recorded.

---

# 37. Next Document

The next planning document will be:

```text
docs/IMPLEMENTATION_PLAN.md
```

It will define:

- Implementation phases.
- Phase dependencies.
- Files created in each phase.
- Codex task boundaries.
- Acceptance criteria.
- Test commands.
- Commit checkpoints.
- Security release gates.
- Deployment sequence.
- Definition of done.
