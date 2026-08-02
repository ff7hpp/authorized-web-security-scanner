# Authorized Web Security Scanner

## Project Charter

**Document Version:** 0.1
**Project Status:** Planning
**Project Owner:** X
**Repository:** `authorized-web-security-scanner`

---

## 1. Project Overview

The Authorized Web Security Scanner is a defensive cybersecurity platform designed to help users assess the security posture of websites and web applications that they own or are explicitly authorized to test.

The platform will provide a structured workflow for adding a target, verifying ownership or authorization, running controlled security checks, reviewing findings, and generating professional security reports.

The project is not intended to be an unrestricted offensive scanning tool.

---

## 2. Product Vision

Build a secure, understandable, and professional web application that allows authorized users to:

1. Register and authenticate securely.
2. Add websites or web applications as scanning targets.
3. Verify control or authorization over each target.
4. Define the permitted scanning scope.
5. Run safe passive security assessments.
6. Run limited active assessments only after explicit authorization.
7. Monitor scan progress.
8. Review security findings and supporting evidence.
9. Receive clear remediation recommendations.
10. Generate downloadable security reports.

The final system should be suitable as:

* A software engineering project.
* A cybersecurity learning platform.
* A portfolio project.
* A foundation for a larger defensive security product.

---

## 3. Problem Statement

Website owners and junior developers may not know how to identify common web security configuration problems.

Existing professional security tools can be:

* Expensive.
* Difficult for beginners.
* Too broad for small projects.
* Difficult to configure safely.
* Focused on technical results without understandable remediation guidance.

This project will provide a guided and controlled security assessment experience with readable results and clear recommendations.

---

## 4. Intended Users

### 4.1 Standard User

A standard user can:

* Create an account.
* Add and manage owned targets.
* Verify ownership of targets.
* Start permitted scans.
* View personal scan history.
* Review findings.
* Generate and download reports.

### 4.2 Administrator

An administrator can:

* Manage users.
* Review targets and verification status.
* monitor scans and worker health.
* Review audit records.
* Suspend abusive accounts.
* configure scanner limits.
* inspect failed tasks and system errors.

### 4.3 Developer or Student

A developer or student can use the project to learn:

* React frontend development.
* Django REST API development.
* PostgreSQL database design.
* Background task processing.
* Secure URL validation.
* Defensive web security concepts.
* Testing and deployment workflows.

---

## 5. Core Product Goals

The project must:

1. Provide secure user registration and authentication.
2. Allow each user to manage only their own targets and scans.
3. verify ownership or authorization before active scanning.
4. prevent requests to internal, private, or unsafe network destinations.
5. perform passive security checks safely.
6. process scans asynchronously.
7. store findings using a consistent data model.
8. explain why each finding matters.
9. provide clear remediation instructions.
10. generate professional reports.
11. include automated tests.
12. maintain an audit trail for sensitive operations.
13. use environment-based configuration.
14. support local development and cloud deployment.

---

## 6. Non-Goals

The first version will not:

* Scan arbitrary websites without authorization.
* Provide unrestricted internet-wide scanning.
* Exploit discovered vulnerabilities.
* modify target data.
* upload malware.
* execute destructive payloads.
* bypass authentication controls.
* perform denial-of-service testing.
* perform password attacks.
* provide stealth or evasion functionality.
* guarantee that a target is completely secure.
* replace a professional penetration test.
* claim that every finding is confirmed without sufficient evidence.

---

## 7. Authorization and Ethical Boundary

Every target must be owned by the user or covered by explicit testing authorization.

The system must include:

* An authorization confirmation.
* A target ownership verification process.
* A defined target scope.
* Request limits.
* Concurrency limits.
* Scan timeouts.
* Audit logging.
* A record of who started each scan.
* A record of when authorization was confirmed.

Active scanning must remain disabled until the target has been verified.

The scanner must never be represented as permission to test third-party systems.

---

## 8. Initial Product Scope

### 8.1 Authentication

The platform will support:

* User registration.
* User login.
* Access token renewal.
* Secure logout.
* Password reset.
* Role-based permissions.
* Account status management.

### 8.2 Target Management

Users will be able to:

* Add a target.
* Provide a target name.
* Provide the target URL.
* View target verification status.
* verify target ownership.
* define the allowed host and paths.
* disable or delete a target.
* view target scan history.

### 8.3 Scan Management

Users will be able to:

* Select an authorized target.
* Choose an allowed scan profile.
* Start a scan.
* View scan status.
* View scan progress.
* cancel a permitted scan.
* review completed scans.
* inspect failed scans.
* repeat a scan when allowed.

### 8.4 Findings

Each finding should include:

* Finding title.
* Category.
* Severity.
* Confidence level.
* Validation status.
* Affected URL or component.
* Description.
* Security impact.
* Supporting evidence.
* Recommended remediation.
* Relevant references.
* Detection timestamp.

### 8.5 Reports

The platform will generate reports containing:

* Report information.
* Target information.
* Scan scope.
* Scan date and duration.
* Executive summary.
* Risk overview.
* Finding statistics.
* Detailed findings.
* Remediation guidance.
* Scanner limitations.
* Authorization notice.

---

## 9. Scan Types

### 9.1 Passive Scan

Passive scanning will be the default scan mode.

It may inspect:

* HTTP security headers.
* HTTPS usage.
* TLS certificate information.
* Cookie security attributes.
* Redirect behavior.
* Publicly returned server metadata.
* Safe response characteristics.
* Common security configuration issues.

Passive checks must avoid changing target data.

### 9.2 Authorized Active Scan

Active scanning will be implemented only after target verification and security controls are complete.

It must require:

* Verified target ownership.
* Explicit user confirmation.
* A defined scan scope.
* Strict request limits.
* Safe test cases.
* A maximum scan duration.
* Complete audit logging.
* An emergency cancellation mechanism.

Active scanning must not use destructive tests.

---

## 10. Finding Classification

Findings must not be classified only by severity.

Every finding will contain:

### Severity

* Critical
* High
* Medium
* Low
* Informational

### Confidence

* High
* Medium
* Low

### Validation Status

* Confirmed
* Likely
* Potential
* Informational
* Passed
* Inconclusive
* Error

A publicly accessible page or a successful HTTP response must not automatically be treated as a confirmed vulnerability.

---

## 11. Proposed Technical Direction

The initial technical direction is:

### Frontend

* React
* TypeScript
* Vite
* Tailwind CSS
* React Router
* TanStack Query
* Accessible reusable components

### Backend

* Python
* Django
* Django REST Framework
* PostgreSQL
* Celery
* Redis

### Reporting

* Server-side PDF generation.
* Persistent report storage.
* Protected report download endpoints.

### Local Development

* Docker Compose.
* PostgreSQL container.
* Redis container.
* Backend development server.
* Frontend development server.

### Testing

* Backend unit tests.
* API integration tests.
* Scanner service tests.
* URL validation tests.
* Frontend component tests.
* End-to-end tests.
* Security regression tests.

These technologies remain subject to review before implementation begins.

---

## 12. Security Principles

The project will follow these principles:

1. Deny by default.
2. Require explicit authorization.
3. Use least privilege.
4. Never trust user-provided URLs.
5. Validate destinations before every request.
6. Block private and internal network ranges.
7. Revalidate redirected destinations.
8. limit ports, redirects, response sizes, and execution time.
9. Separate user data strictly.
10. Store the minimum necessary evidence.
11. Never expose application secrets.
12. Record sensitive operations in audit logs.
13. Fail safely.
14. Treat scanner output as evidence requiring interpretation.
15. Avoid claiming certainty without sufficient validation.

---

## 13. SSRF Protection Requirements

Before the scanner sends any request, the system must:

* Normalize the URL.
* allow only supported protocols.
* reject embedded credentials.
* validate the hostname.
* resolve the hostname safely.
* reject loopback addresses.
* reject private addresses.
* reject link-local addresses.
* reject reserved addresses.
* reject cloud metadata destinations.
* restrict target ports.
* limit redirects.
* validate every redirect destination.
* protect against DNS rebinding.
* apply connection and read timeouts.
* limit downloaded response sizes.

These controls must be implemented and tested before active scanning is enabled.

---

## 14. Secrets and API Keys

No real API key, password, token, database credential, or private certificate may be committed to the repository.

The repository may contain only placeholder variables in:

```text
.env.example
```

Examples:

```text
DJANGO_SECRET_KEY=
DATABASE_URL=
REDIS_URL=
REPORT_STORAGE_KEY=
ERROR_TRACKING_DSN=
```

Real secrets must be stored using:

* A local uncommitted `.env` file during development.
* GitHub repository secrets for automated workflows.
* Hosting-provider environment variables for deployment.
* A managed secrets service when required.

The `.gitignore` file must exclude:

```text
.env
.env.local
.env.production
*.pem
*.key
credentials.json
```

Any accidentally exposed secret must be revoked and replaced immediately.

---

## 15. External Services and Free APIs

An external API or open-source repository must not be added only because it is free.

Every candidate dependency or service must be reviewed for:

* Purpose.
* Official source.
* License.
* Authentication method.
* Free-tier limitations.
* Rate limits.
* Data handling.
* Privacy impact.
* Security history.
* Maintenance activity.
* Service reliability.
* Vendor lock-in.
* Replacement strategy.

The application must remain functional when a non-essential external service is unavailable.

All approved services will be recorded later in:

```text
docs/EXTERNAL_SERVICES.md
```

---

## 16. Data Model Direction

The initial domain entities are:

* User
* Target
* TargetVerification
* ScanProfile
* Scan
* ScanEvent
* Finding
* FindingEvidence
* Report
* AuditLog

The final database schema will be written only after the requirements and security model are approved.

---

## 17. Main User Workflow

The expected workflow is:

1. The user creates an account.
2. The user signs in.
3. The user adds a target.
4. The system validates the target URL.
5. The user verifies ownership or authorization.
6. The user defines the permitted scope.
7. The user selects an allowed scan profile.
8. The backend creates a scan record.
9. A background worker processes the scan.
10. The user monitors scan progress.
11. Findings are saved.
12. The user reviews the findings.
13. The user generates a report.
14. The operation is recorded in the audit log.

---

## 18. Delivery Strategy

The project will be implemented in small, testable phases.

Each phase must include:

* A defined objective.
* Files allowed to change.
* Functional requirements.
* Security requirements.
* Acceptance criteria.
* Commands to run.
* Automated tests.
* A review of changed files.
* Known limitations.
* A Git commit after successful verification.

No phase will be considered complete only because code was generated.

A phase is complete only when its acceptance criteria and required tests pass.

---

## 19. Initial Development Phases

The planned phases are:

1. Project definition and requirements.
2. Architecture and security model.
3. Repository foundation.
4. Backend foundation.
5. Authentication and permissions.
6. Target management.
7. Target verification.
8. URL validation and SSRF protection.
9. Passive scanner engine.
10. Asynchronous scan processing.
11. Findings and evidence.
12. Frontend foundation.
13. Dashboard and target interface.
14. Scan progress and results interface.
15. Report generation.
16. Authorized active scanning.
17. Integration and end-to-end testing.
18. Deployment and monitoring.
19. Final security review.
20. Documentation and release.

---

## 20. Project Success Criteria

The initial release will be considered successful when:

* Users can authenticate securely.
* Users can access only their own data.
* Targets require verification before active scanning.
* Unsafe network destinations are blocked.
* Passive scans complete asynchronously.
* Scan failures are handled safely.
* Findings use consistent classifications.
* Reports can be generated and downloaded securely.
* Important actions are audited.
* Backend tests pass.
* Frontend tests pass.
* End-to-end tests pass.
* Security regression tests pass.
* No secrets exist in the repository.
* Local setup instructions are complete.
* Deployment instructions are complete.

---

## 21. Current Decisions

The following decisions are currently accepted:

* The product is defensive and authorization-based.
* The repository will begin as private.
* Development will be performed incrementally.
* Passive scanning will be built before active scanning.
* Security controls will be built before active scanning.
* API keys will never be committed.
* Every implementation phase will include tests.
* Scanner findings will include severity, confidence, and validation status.
* The project will not promise perfect vulnerability detection.
* The original blueprint will be rewritten before application coding begins.

---

## 22. Pending Decisions

The following items will be decided during the next planning stages:

* Final project name and branding.
* Exact frontend design system.
* Final framework and dependency versions.
* Authentication token strategy.
* Target verification methods.
* Exact passive checks.
* Exact active checks.
* Report storage provider.
* Hosting providers.
* Monitoring provider.
* Email provider.
* Free external APIs.
* Data retention policy.
* Account deletion policy.
* Scan quotas.
* Administrative workflow.
* Deployment environments.

---

## 23. Next Required Document

The next document to create is:

```text
docs/REQUIREMENTS.md
```

That document will define the complete functional requirements, non-functional requirements, user roles, workflows, edge cases, validation rules, and acceptance criteria before the final Blueprint is written.
