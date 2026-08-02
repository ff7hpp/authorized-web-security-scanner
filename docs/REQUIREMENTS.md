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

The initial system will contain the following domain entities:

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

Example pattern:

```text
https://username:password@example.com
