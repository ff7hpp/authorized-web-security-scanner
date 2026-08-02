# Authorized Web Security Scanner

## REST API Specification

**Document Version:** 0.1  
**API Version:** v1  
**Project Status:** Planning  
**Project Owner:** X  
**Repository:** `authorized-web-security-scanner`

**Related Documents:**

- `PROJECT_CHARTER.md`
- `docs/REQUIREMENTS.md`
- `docs/SECURITY_MODEL.md`
- `docs/ARCHITECTURE.md`
- `docs/DATABASE_SCHEMA.md`

---

# 1. Purpose

This document defines the planned REST API contract for the Authorized Web Security Scanner.

It specifies:

- API conventions.
- Authentication behavior.
- Authorization requirements.
- Request and response formats.
- Resource endpoints.
- Validation rules.
- Pagination.
- Filtering.
- Ordering.
- Idempotency.
- Rate limiting.
- Error handling.
- Scan progress behavior.
- Report download behavior.
- Administrative endpoints.
- API security requirements.

This document defines the external API contract.

Implementation details may change internally as long as the documented contract remains compatible.

---

# 2. API Style

The platform will expose a versioned REST API.

Base path:

```text
/api/v1/
```

Example production base URL:

```text
https://api.example.com/api/v1/
```

The actual domain will be selected during deployment.

---

# 3. API Principles

The API will follow these principles:

1. Use JSON for normal request and response bodies.
2. Use UUIDs for public resource identifiers.
3. Enforce authentication and authorization on the backend.
4. Enforce object ownership before returning resources.
5. Return consistent error objects.
6. Use appropriate HTTP status codes.
7. Support pagination for list endpoints.
8. Restrict filtering and ordering to approved fields.
9. Require idempotency for sensitive create operations.
10. Avoid exposing internal implementation details.
11. Avoid returning secrets or raw credentials.
12. Use asynchronous responses for long-running tasks.
13. Treat all user-provided URLs as untrusted input.
14. Never allow scan creation using an arbitrary URL directly.
15. Require scans to reference stored targets, scopes, and profiles.
16. Include request identifiers for diagnostics.
17. Apply operation-specific rate limits.
18. Preserve compatibility within API version `v1`.

---

# 4. Content Types

Normal API requests use:

```http
Content-Type: application/json
```

Normal API responses use:

```http
Content-Type: application/json
```

PDF report downloads use:

```http
Content-Type: application/pdf
```

Unsupported content types should return:

```text
415 Unsupported Media Type
```

---

# 5. Character Encoding

JSON responses must use UTF-8.

Example:

```http
Content-Type: application/json; charset=utf-8
```

User-controlled text must be validated and safely encoded.

---

# 6. Authentication Architecture

The proposed authentication design uses:

- A short-lived access token.
- A rotating refresh credential.
- A secure `HttpOnly` refresh cookie.
- Backend session revocation.
- CSRF protection for cookie-authenticated endpoints.
- Access tokens stored in frontend memory rather than persistent browser storage.

---

## 6.1 Access Token

The access token is returned in the login or refresh response.

It is sent using:

```http
Authorization: Bearer <access-token>
```

The access token must:

- Have a short lifetime.
- Contain only required claims.
- Be signed using an approved algorithm.
- Be rejected after expiration.
- Be rejected when the account is suspended or disabled.
- Not contain passwords, API keys, or sensitive target data.

---

## 6.2 Refresh Credential

The refresh credential will be stored in a cookie similar to:

```http
Set-Cookie: refresh_token=<value>; HttpOnly; Secure; SameSite=Lax; Path=/api/v1/auth/
```

Production requirements:

- `HttpOnly` enabled.
- `Secure` enabled.
- Restricted path.
- Appropriate `SameSite` policy.
- Rotation after successful refresh.
- Revocation support.
- Expiration.
- Server-side session record.

The exact cookie name may change before implementation.

---

## 6.3 CSRF Protection

Endpoints that authenticate using the refresh cookie must require CSRF protection.

This includes:

- Token refresh.
- Logout.
- Refresh-session revocation.
- Other cookie-authenticated sensitive operations.

The frontend must send the approved CSRF header.

Conceptual example:

```http
X-CSRFToken: <csrf-token>
```

The final CSRF cookie and header names will follow Django configuration.

---

## 6.4 Authentication Failure

Invalid authentication must return:

```text
401 Unauthorized
```

Expired or invalid credentials must not reveal sensitive validation details.

---

# 7. Standard Request Headers

Supported request headers include:

```http
Authorization: Bearer <access-token>
Content-Type: application/json
Accept: application/json
Idempotency-Key: <unique-value>
X-CSRFToken: <csrf-token>
```

The client may optionally send:

```http
X-Request-ID: <uuid>
```

The server remains responsible for validating or replacing invalid request identifiers.

---

# 8. Standard Response Headers

Relevant responses should include:

```http
X-Request-ID: <uuid>
```

Rate-limited responses should include:

```http
Retry-After: <seconds>
```

Pagination may include navigation links in the response body rather than headers.

Sensitive authenticated responses should use appropriate cache controls, such as:

```http
Cache-Control: no-store
```

---

# 9. Request Identification

Every API request should receive a unique request identifier.

The identifier will be:

- Generated by the server when absent.
- Included in structured logs.
- Included in relevant audit events.
- Included in error responses.
- Returned using `X-Request-ID`.

Request identifiers must not contain secrets.

---

# 10. Date and Time Format

All API timestamps use ISO 8601 UTC.

Example:

```text
2026-08-02T15:30:00Z
```

The API must not return ambiguous local timestamps.

---

# 11. UUID Format

Public resource identifiers use standard UUID strings.

Example:

```text
2f7bca2c-e073-4ef1-afd2-64640f5817cb
```

Invalid UUIDs should return a safe validation error or `404`, depending on endpoint behavior.

UUIDs do not replace authorization.

---

# 12. Standard Success Responses

## 12.1 Single Resource

Example:

```json
{
  "data": {
    "id": "uuid",
    "type": "target",
    "name": "Example Website"
  }
}
```

---

## 12.2 Resource Collection

Example:

```json
{
  "data": [],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total_items": 0,
    "total_pages": 0,
    "next": null,
    "previous": null
  }
}
```

---

## 12.3 Accepted Background Task

Long-running operations should return:

```text
202 Accepted
```

Example:

```json
{
  "data": {
    "id": "scan-uuid",
    "status": "queued",
    "status_url": "/api/v1/scans/scan-uuid/"
  }
}
```

---

# 13. Standard Error Format

All API errors should follow this structure:

```json
{
  "error": {
    "code": "target_not_verified",
    "message": "The target must be verified before this scan profile can run.",
    "details": {},
    "request_id": "request-uuid"
  }
}
```

---

## 13.1 Error Fields

| Field | Type | Required | Description |
|---|---|---:|---|
| `code` | string | Yes | Stable machine-readable error code |
| `message` | string | Yes | Safe user-readable description |
| `details` | object | Yes | Safe structured validation details |
| `request_id` | UUID | Yes | Diagnostic correlation identifier |

---

## 13.2 Validation Error Example

```json
{
  "error": {
    "code": "validation_error",
    "message": "One or more fields are invalid.",
    "details": {
      "email": [
        {
          "code": "invalid_email",
          "message": "Enter a valid email address."
        }
      ],
      "password": [
        {
          "code": "password_too_weak",
          "message": "The password does not meet the security requirements."
        }
      ]
    },
    "request_id": "request-uuid"
  }
}
```

---

## 13.3 Prohibited Error Information

API errors must not reveal:

- Stack traces.
- Source-code paths.
- Database queries.
- Database credentials.
- Redis details.
- Celery internals.
- Environment variables.
- Secret keys.
- Raw authentication tokens.
- Internal storage paths.
- Complete target response bodies.

---

# 14. HTTP Status Codes

The API will commonly use:

| Status | Meaning |
|---:|---|
| `200` | Successful request |
| `201` | Resource created |
| `202` | Background operation accepted |
| `204` | Successful operation with no body |
| `400` | Invalid request |
| `401` | Authentication required or invalid |
| `403` | Authenticated but not authorized |
| `404` | Resource not found or not visible |
| `409` | Resource or state conflict |
| `412` | Precondition failed |
| `415` | Unsupported content type |
| `422` | Semantically invalid operation |
| `429` | Rate limit exceeded |
| `500` | Unexpected server failure |
| `502` | External dependency failure |
| `503` | Service unavailable |

The API may return `404` instead of `403` when revealing resource existence would create an ownership-information leak.

---

# 15. Pagination

List endpoints must support pagination.

Query parameters:

```text
?page=1
&page_size=20
```

Default page size:

```text
20
```

Maximum page size:

```text
100
```

Exact defaults remain configurable but must remain consistent within API version `v1`.

---

## 15.1 Pagination Response

```json
{
  "data": [],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total_items": 145,
    "total_pages": 8,
    "next": "/api/v1/scans/?page=2&page_size=20",
    "previous": null
  }
}
```

---

# 16. Filtering

Filtering must use explicitly approved fields.

Examples:

```text
?status=completed
?severity=high
?target_id=<uuid>
?created_after=2026-08-01T00:00:00Z
?created_before=2026-08-31T23:59:59Z
```

Unknown filter fields should be rejected or ignored consistently.

Approved behavior will be documented per endpoint.

---

# 17. Ordering

Ordering uses:

```text
?ordering=-created_at
```

A leading minus sign indicates descending order.

Only approved ordering fields are permitted.

Arbitrary model-field ordering is prohibited.

---

# 18. Search

Selected list endpoints may support:

```text
?search=example
```

Search must be:

- Length limited.
- Rate limited.
- Restricted to approved text fields.
- Safe from raw SQL injection.
- Scoped to resources visible to the authenticated user.

---

# 19. Idempotency

Sensitive create operations must support or require:

```http
Idempotency-Key: <unique-client-generated-value>
```

Required initially for:

- Scan creation.
- Report generation.
- Sensitive administrative state changes.

---

## 19.1 Idempotency Behavior

The server should bind an idempotency record to:

- Authenticated user.
- Endpoint.
- HTTP method.
- Request payload digest.
- Idempotency key.
- Response result.
- Expiration.

Submitting the same key and same payload should return the original result.

Submitting the same key with a different payload should return:

```text
409 Conflict
```

Example error code:

```text
idempotency_key_reused
```

---

# 20. Rate Limiting

Rate limits must exist for:

- Registration.
- Login.
- Password reset.
- Token refresh.
- Target creation.
- Verification attempts.
- Scan creation.
- Scan cancellation.
- Report generation.
- Report download.
- Administrative operations.

Rate limits may consider:

- Source IP.
- Account.
- Target.
- Endpoint.
- Operation cost.
- Time window.

---

## 20.1 Rate-Limit Response

```text
429 Too Many Requests
```

Example:

```json
{
  "error": {
    "code": "rate_limit_exceeded",
    "message": "Too many requests. Try again later.",
    "details": {
      "retry_after_seconds": 60
    },
    "request_id": "request-uuid"
  }
}
```

The response should include:

```http
Retry-After: 60
```

Exact limits will be configurable and documented before deployment.

---

# 21. Resource Ownership

Normal users may access only resources they own directly or indirectly.

Examples:

```text
Target.owner_id == authenticated_user.id
Scan.requested_by_id == authenticated_user.id
Finding.scan.requested_by_id == authenticated_user.id
Report.owner_id == authenticated_user.id
```

Ownership must be enforced before serialization.

Frontend route protection is not sufficient.

---

# 22. Health Endpoints

Health endpoints may exist outside the versioned API path.

---

## 22.1 Liveness

```http
GET /health/live/
```

Purpose:

- Confirm that the process is running.
- Avoid checking every external dependency.

Response:

```json
{
  "status": "ok"
}
```

Status:

```text
200 OK
```

---

## 22.2 Readiness

```http
GET /health/ready/
```

Purpose:

- Confirm that required dependencies are available.
- Check database connectivity.
- Check essential configuration.
- Check required queue connectivity where appropriate.

Public response:

```json
{
  "status": "ready"
}
```

or:

```json
{
  "status": "not_ready"
}
```

Detailed dependency failures must not be exposed publicly.

---

# 23. Authentication Endpoints

---

## 23.1 Register User

```http
POST /api/v1/auth/register/
```

Authentication:

```text
Not required
```

Request:

```json
{
  "username": "example_user",
  "email": "user@example.com",
  "password": "user-provided-password",
  "password_confirmation": "user-provided-password",
  "terms_version": "2026-01",
  "terms_accepted": true
}
```

Validation:

- Username is required.
- Email is required.
- Password is required.
- Password confirmation must match.
- Email must be unique case-insensitively.
- Username must be unique case-insensitively.
- Password must pass security validation.
- Terms acceptance must be true.
- Terms version must be current or approved.

Success:

```text
201 Created
```

Response:

```json
{
  "data": {
    "user": {
      "id": "user-uuid",
      "username": "example_user",
      "email": "user@example.com",
      "role": "user",
      "account_status": "pending_verification",
      "email_verified_at": null,
      "created_at": "2026-08-02T15:30:00Z"
    },
    "email_verification_required": true
  }
}
```

The registration endpoint must ignore or reject user-submitted values for:

- Role.
- Account status.
- Staff status.
- Superuser status.
- Email verification status.

---

## 23.2 Verify Email

```http
POST /api/v1/auth/email-verification/confirm/
```

Authentication:

```text
Not required
```

Request:

```json
{
  "token": "single-use-email-verification-token"
}
```

Success:

```text
200 OK
```

Response:

```json
{
  "data": {
    "email_verified": true,
    "account_status": "active"
  }
}
```

The token must:

- Be single-use.
- Be expiring.
- Be stored only as a digest.
- Be invalid after successful use.
- Not appear in logs.

---

## 23.3 Resend Email Verification

```http
POST /api/v1/auth/email-verification/resend/
```

Request:

```json
{
  "email": "user@example.com"
}
```

Response must be generic regardless of whether the account exists.

Success:

```text
202 Accepted
```

Response:

```json
{
  "data": {
    "message": "If the account is eligible, verification instructions will be sent."
  }
}
```

---

## 23.4 Login

```http
POST /api/v1/auth/login/
```

Authentication:

```text
Not required
```

Request:

```json
{
  "identifier": "user@example.com",
  "password": "user-provided-password"
}
```

The identifier may support:

- Email.
- Username.

Success:

```text
200 OK
```

Response:

```json
{
  "data": {
    "access_token": "short-lived-access-token",
    "token_type": "Bearer",
    "expires_in": 600,
    "user": {
      "id": "user-uuid",
      "username": "example_user",
      "email": "user@example.com",
      "role": "user",
      "account_status": "active"
    }
  }
}
```

The response also sets the secure refresh cookie.

Authentication failures must use a generic message.

Example error code:

```text
invalid_credentials
```

The endpoint must not reveal whether:

- The email exists.
- The username exists.
- The password was incorrect.
- The account is suspended before authentication validation completes.

---

## 23.5 Refresh Access Token

```http
POST /api/v1/auth/token/refresh/
```

Authentication:

```text
Refresh cookie and CSRF protection
```

Request body:

```json
{}
```

Success:

```text
200 OK
```

Response:

```json
{
  "data": {
    "access_token": "new-short-lived-access-token",
    "token_type": "Bearer",
    "expires_in": 600
  }
}
```

The refresh credential should rotate after successful use.

Reuse of an invalidated rotating credential should trigger session-security handling.

---

## 23.6 Logout

```http
POST /api/v1/auth/logout/
```

Authentication:

```text
Refresh cookie and CSRF protection
```

Request:

```json
{}
```

Success:

```text
204 No Content
```

The current refresh session must be revoked.

The refresh cookie must be cleared.

---

## 23.7 Logout All Sessions

```http
POST /api/v1/auth/logout-all/
```

Authentication:

```text
Required
```

Purpose:

- Revoke all refresh sessions belonging to the current user.

Success:

```text
204 No Content
```

A recent-authentication requirement may be added.

---

## 23.8 Request Password Reset

```http
POST /api/v1/auth/password-reset/request/
```

Authentication:

```text
Not required
```

Request:

```json
{
  "email": "user@example.com"
}
```

Success:

```text
202 Accepted
```

Response:

```json
{
  "data": {
    "message": "If the account is eligible, password reset instructions will be sent."
  }
}
```

The response must not reveal account existence.

---

## 23.9 Confirm Password Reset

```http
POST /api/v1/auth/password-reset/confirm/
```

Request:

```json
{
  "token": "single-use-reset-token",
  "new_password": "new-user-password",
  "new_password_confirmation": "new-user-password"
}
```

Success:

```text
204 No Content
```

After successful reset:

- The reset token becomes invalid.
- Existing sessions should be revoked or reviewed.
- A security audit event must be recorded.

---

# 24. Current User Endpoints

---

## 24.1 Get Current User

```http
GET /api/v1/users/me/
```

Authentication:

```text
Required
```

Response:

```json
{
  "data": {
    "id": "user-uuid",
    "username": "example_user",
    "email": "user@example.com",
    "role": "user",
    "account_status": "active",
    "email_verified_at": "2026-08-02T15:30:00Z",
    "terms_version": "2026-01",
    "created_at": "2026-08-02T15:00:00Z",
    "updated_at": "2026-08-02T15:30:00Z"
  }
}
```

Sensitive authentication-session values must not be included.

---

## 24.2 Update Current User

```http
PATCH /api/v1/users/me/
```

Authentication:

```text
Required
```

Allowed request fields:

```json
{
  "username": "updated_username"
}
```

Fields such as the following must not be writable:

- Role.
- Account status.
- Staff status.
- Superuser status.
- Email verification status.

Email changes should use a separate verified workflow.

---

## 24.3 Change Password

```http
POST /api/v1/users/me/change-password/
```

Authentication:

```text
Required
```

Request:

```json
{
  "current_password": "current-password",
  "new_password": "new-password",
  "new_password_confirmation": "new-password"
}
```

Success:

```text
204 No Content
```

The operation should revoke other active sessions.

---

## 24.4 Request Account Deletion

```http
POST /api/v1/users/me/request-deletion/
```

Authentication:

```text
Required
```

Request:

```json
{
  "password": "current-password",
  "confirmation": "DELETE MY ACCOUNT"
}
```

Success:

```text
202 Accepted
```

Response:

```json
{
  "data": {
    "account_status": "deletion_pending",
    "deletion_requested_at": "2026-08-02T15:30:00Z"
  }
}
```

The deletion workflow must follow the retention policy.

---

# 25. Target Endpoints

---

## 25.1 List Targets

```http
GET /api/v1/targets/
```

Authentication:

```text
Required
```

Supported filters:

```text
status
hostname
created_after
created_before
```

Supported ordering:

```text
name
created_at
updated_at
status
```

Example:

```http
GET /api/v1/targets/?status=verified&ordering=-created_at
```

Response:

```json
{
  "data": [
    {
      "id": "target-uuid",
      "name": "Example Website",
      "description": "Main production website",
      "original_url": "https://example.com",
      "normalized_url": "https://example.com/",
      "scheme": "https",
      "hostname": "example.com",
      "port": 443,
      "status": "verified",
      "verified_at": "2026-08-02T15:30:00Z",
      "verification_expires_at": "2026-11-02T15:30:00Z",
      "created_at": "2026-08-02T14:00:00Z",
      "updated_at": "2026-08-02T15:30:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total_items": 1,
    "total_pages": 1,
    "next": null,
    "previous": null
  }
}
```

Only the authenticated user's targets may appear.

---

## 25.2 Create Target

```http
POST /api/v1/targets/
```

Authentication:

```text
Required
```

Request:

```json
{
  "name": "Example Website",
  "description": "Main production website",
  "url": "https://example.com"
}
```

The endpoint must:

1. Validate the URL format.
2. Normalize the URL.
3. Reject unsupported schemes.
4. Reject embedded credentials.
5. Reject invalid or ambiguous hostnames.
6. Validate the port.
7. Store the target as pending verification.
8. Create an audit event.

The endpoint must not perform unrestricted scanning.

Success:

```text
201 Created
```

Response:

```json
{
  "data": {
    "id": "target-uuid",
    "name": "Example Website",
    "description": "Main production website",
    "original_url": "https://example.com",
    "normalized_url": "https://example.com/",
    "scheme": "https",
    "hostname": "example.com",
    "port": 443,
    "status": "pending_verification",
    "verified_at": null,
    "verification_expires_at": null,
    "created_at": "2026-08-02T15:30:00Z",
    "updated_at": "2026-08-02T15:30:00Z"
  }
}
```

---

## 25.3 Get Target

```http
GET /api/v1/targets/{target_id}/
```

Authentication:

```text
Required
```

Ownership:

```text
Target must belong to the authenticated user.
```

Response includes:

- Target information.
- Current verification status.
- Active scope summary.
- Recent scan summary.
- Allowed actions.

Example:

```json
{
  "data": {
    "id": "target-uuid",
    "name": "Example Website",
    "description": "Main production website",
    "normalized_url": "https://example.com/",
    "scheme": "https",
    "hostname": "example.com",
    "port": 443,
    "status": "verified",
    "verified_at": "2026-08-02T15:30:00Z",
    "verification_expires_at": "2026-11-02T15:30:00Z",
    "active_scope": {
      "id": "scope-uuid",
      "version": 1
    },
    "permissions": {
      "can_update": true,
      "can_delete": true,
      "can_verify": false,
      "can_start_passive_scan": true,
      "can_start_active_scan": true
    },
    "created_at": "2026-08-02T14:00:00Z",
    "updated_at": "2026-08-02T15:30:00Z"
  }
}
```

---

## 25.4 Update Target

```http
PATCH /api/v1/targets/{target_id}/
```

Authentication:

```text
Required
```

Allowed fields:

```json
{
  "name": "Updated Website Name",
  "description": "Updated description"
}
```

Changing the hostname, scheme, port, or normalized URL should require creation of a new target or a controlled re-verification workflow.

A normal update must not silently expand scan authorization.

---

## 25.5 Disable Target

```http
POST /api/v1/targets/{target_id}/disable/
```

Authentication:

```text
Required
```

Success:

```text
200 OK
```

Response:

```json
{
  "data": {
    "id": "target-uuid",
    "status": "disabled",
    "disabled_at": "2026-08-02T15:30:00Z"
  }
}
```

Disabling a target must prevent new scans.

Eligible queued scans should be cancelled or blocked before execution.

---

## 25.6 Enable Target

```http
POST /api/v1/targets/{target_id}/enable/
```

Authentication:

```text
Required
```

The target may return to:

- `verified`, when verification remains valid.
- `verification_expired`, when re-verification is required.
- `pending_verification`, when no valid verification exists.

---

## 25.7 Delete Target

```http
DELETE /api/v1/targets/{target_id}/
```

Authentication:

```text
Required
```

Behavior:

- Soft-delete the target.
- Prevent new scans.
- Preserve retained historical scans.
- Record an audit event.
- Apply the retention policy.

Success:

```text
204 No Content
```

---

# 26. Target Verification Endpoints

---

## 26.1 List Target Verifications

```http
GET /api/v1/targets/{target_id}/verifications/
```

Authentication:

```text
Required
```

Response must not return:

- Raw verification tokens.
- Token digests.
- Internal resolver diagnostics.
- Secret validation data.

---

## 26.2 Create Verification

```http
POST /api/v1/targets/{target_id}/verifications/
```

Authentication:

```text
Required
```

Request:

```json
{
  "method": "dns_txt"
}
```

Supported methods:

```text
dns_txt
http_file
html_meta
```

Success:

```text
201 Created
```

Example DNS response:

```json
{
  "data": {
    "id": "verification-uuid",
    "target_id": "target-uuid",
    "method": "dns_txt",
    "status": "pending",
    "expires_at": "2026-08-03T15:30:00Z",
    "instructions": {
      "record_type": "TXT",
      "record_name": "_authorized-scanner.example.com",
      "record_value": "authorized-scanner-verification=generated-token"
    },
    "secret_display_notice": "The verification value is shown only when the verification is created."
  }
}
```

The raw verification value:

- May be returned only when initially created.
- Must not be returned by later GET requests.
- Must not be logged.
- Must be stored only as a digest.

---

## 26.3 Get Verification

```http
GET /api/v1/targets/{target_id}/verifications/{verification_id}/
```

Response:

```json
{
  "data": {
    "id": "verification-uuid",
    "target_id": "target-uuid",
    "method": "dns_txt",
    "status": "pending",
    "attempt_count": 0,
    "maximum_attempts": 10,
    "last_attempt_at": null,
    "verified_at": null,
    "expires_at": "2026-08-03T15:30:00Z",
    "created_at": "2026-08-02T15:30:00Z"
  }
}
```

---

## 26.4 Check Verification

```http
POST /api/v1/targets/{target_id}/verifications/{verification_id}/check/
```

Authentication:

```text
Required
```

Request:

```json
{}
```

The verification operation may run asynchronously.

Success:

```text
202 Accepted
```

Response:

```json
{
  "data": {
    "id": "verification-uuid",
    "status": "checking",
    "status_url": "/api/v1/targets/target-uuid/verifications/verification-uuid/"
  }
}
```

The verification worker must:

- Reload current target state.
- Validate the target through the Safe Transport Gateway when HTTP is required.
- Apply DNS and IP safety rules.
- Enforce attempt limits.
- Record the result.
- Record an audit event.

---

## 26.5 Revoke Verification

```http
POST /api/v1/targets/{target_id}/verifications/{verification_id}/revoke/
```

Authentication:

```text
Required
```

Success:

```text
200 OK
```

Response:

```json
{
  "data": {
    "id": "verification-uuid",
    "status": "revoked",
    "revoked_at": "2026-08-02T15:30:00Z"
  }
}
```

Revocation must invalidate target eligibility for active scanning when no other valid verification exists.

---

# 27. Scan Scope Endpoints

Scopes are immutable after creation.

Updating a scope creates a new version.

---

## 27.1 List Target Scopes

```http
GET /api/v1/targets/{target_id}/scopes/
```

Authentication:

```text
Required
```

Response:

```json
{
  "data": [
    {
      "id": "scope-uuid",
      "version": 1,
      "allowed_hostname": "example.com",
      "allow_subdomains": false,
      "allowed_paths": ["/"],
      "excluded_paths": ["/logout"],
      "allowed_ports": [443],
      "maximum_requests": 50,
      "maximum_duration_seconds": 300,
      "maximum_concurrency": 3,
      "maximum_redirects": 5,
      "maximum_response_bytes": 1048576,
      "maximum_decompressed_bytes": 2097152,
      "is_active": true,
      "created_at": "2026-08-02T15:30:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total_items": 1,
    "total_pages": 1,
    "next": null,
    "previous": null
  }
}
```

Values shown are examples, not final production limits.

---

## 27.2 Create Scope Version

```http
POST /api/v1/targets/{target_id}/scopes/
```

Authentication:

```text
Required
```

Request:

```json
{
  "allowed_hostname": "example.com",
  "allow_subdomains": false,
  "allowed_paths": ["/"],
  "excluded_paths": ["/logout"],
  "allowed_ports": [443],
  "maximum_requests": 50,
  "maximum_duration_seconds": 300,
  "maximum_concurrency": 3,
  "maximum_redirects": 5,
  "maximum_response_bytes": 1048576,
  "maximum_decompressed_bytes": 2097152
}
```

Validation must ensure:

- Hostname belongs to the target authorization.
- Subdomains are not automatically authorized.
- Paths are normalized.
- Excluded paths are respected.
- Ports are approved.
- Limits do not exceed user or platform maximums.
- Scope does not silently expand target authorization.

Success:

```text
201 Created
```

The new scope is not automatically active unless explicitly requested by approved behavior.

---

## 27.3 Get Scope

```http
GET /api/v1/targets/{target_id}/scopes/{scope_id}/
```

Authentication:

```text
Required
```

---

## 27.4 Activate Scope

```http
POST /api/v1/targets/{target_id}/scopes/{scope_id}/activate/
```

Authentication:

```text
Required
```

Success:

```text
200 OK
```

Response:

```json
{
  "data": {
    "id": "scope-uuid",
    "version": 2,
    "is_active": true
  }
}
```

Activating a scope must deactivate the previous active scope in one transaction.

Existing scans keep their immutable scope snapshots.

---

## 27.5 Archive Scope

```http
POST /api/v1/targets/{target_id}/scopes/{scope_id}/archive/
```

Authentication:

```text
Required
```

An active scope cannot be archived until another eligible scope is activated.

---

# 28. Scan Profile Endpoints

Standard users may view only active profiles available to them.

---

## 28.1 List Scan Profiles

```http
GET /api/v1/scan-profiles/
```

Authentication:

```text
Required
```

Supported filters:

```text
scan_type
requires_verified_target
```

Response:

```json
{
  "data": [
    {
      "id": "profile-uuid",
      "name": "Passive Basic",
      "slug": "passive-basic",
      "version": 1,
      "scan_type": "passive",
      "description": "A controlled passive security assessment.",
      "requires_verified_target": false,
      "maximum_requests": 25,
      "maximum_duration_seconds": 180,
      "maximum_concurrency": 2,
      "detectors": [
        {
          "detector_key": "security_headers",
          "name": "Security Headers",
          "version": "1.0.0"
        }
      ]
    }
  ]
}
```

Internal detector configuration schemas must not be exposed unnecessarily.

---

## 28.2 Get Scan Profile

```http
GET /api/v1/scan-profiles/{profile_id}/
```

Authentication:

```text
Required
```

The response should describe:

- Scan type.
- Requirements.
- Detector categories.
- Request limits.
- Time limits.
- Expected behavior.
- Safety notice.

It must not expose dangerous internal payload details.

---

# 29. Scan Endpoints

---

## 29.1 List Scans

```http
GET /api/v1/scans/
```

Authentication:

```text
Required
```

Supported filters:

```text
status
target_id
profile_id
created_after
created_before
```

Supported ordering:

```text
requested_at
started_at
finished_at
status
finding_count
```

Example:

```http
GET /api/v1/scans/?status=completed&ordering=-requested_at
```

Only the authenticated user's scans may appear.

---

## 29.2 Create Scan

```http
POST /api/v1/scans/
```

Authentication:

```text
Required
```

Required header:

```http
Idempotency-Key: <unique-value>
```

Request:

```json
{
  "target_id": "target-uuid",
  "scope_id": "scope-uuid",
  "scan_profile_id": "profile-uuid",
  "authorization_confirmation": {
    "confirmed": true,
    "terms_version": "2026-01"
  }
}
```

For active scans, the request must additionally contain:

```json
{
  "active_scan_confirmation": {
    "owns_or_is_authorized": true,
    "scope_reviewed": true,
    "test_requests_understood": true,
    "third_party_scanning_prohibited": true
  }
}
```

The endpoint must verify:

1. User authentication.
2. Account status.
3. Email verification where required.
4. Current terms acceptance.
5. Target ownership.
6. Target state.
7. Scope ownership.
8. Scope and target relationship.
9. Profile availability.
10. Profile scan type.
11. Verification state for active profiles.
12. Active-scan release gates.
13. User quota.
14. Target concurrency.
15. Global scan availability.
16. Idempotency key.
17. Emergency scanner-disable state.

The request must not accept:

```json
{
  "url": "https://arbitrary-target.example"
}
```

Scans must reference a stored target.

Success:

```text
202 Accepted
```

Response:

```json
{
  "data": {
    "id": "scan-uuid",
    "target_id": "target-uuid",
    "scan_profile_id": "profile-uuid",
    "status": "queued",
    "progress_percent": 0,
    "current_stage": "queued",
    "requested_at": "2026-08-02T15:30:00Z",
    "status_url": "/api/v1/scans/scan-uuid/"
  }
}
```

The scan record and audit event must be committed before background execution.

If queue submission fails, the API must not claim successful queueing.

---

## 29.3 Get Scan

```http
GET /api/v1/scans/{scan_id}/
```

Authentication:

```text
Required
```

Response:

```json
{
  "data": {
    "id": "scan-uuid",
    "target": {
      "id": "target-uuid",
      "name": "Example Website",
      "hostname": "example.com"
    },
    "profile": {
      "id": "profile-uuid",
      "name": "Passive Basic",
      "slug": "passive-basic",
      "version": 1,
      "scan_type": "passive"
    },
    "status": "running",
    "progress_percent": 45,
    "current_stage": "security_headers",
    "completed_checks": 3,
    "total_checks": 7,
    "request_count": 8,
    "finding_counts": {
      "critical": 0,
      "high": 0,
      "medium": 1,
      "low": 2,
      "informational": 1,
      "total": 4
    },
    "warning_count": 0,
    "requested_at": "2026-08-02T15:30:00Z",
    "queued_at": "2026-08-02T15:30:01Z",
    "started_at": "2026-08-02T15:30:03Z",
    "finished_at": null,
    "cancellation_requested_at": null,
    "cancelled_at": null,
    "permissions": {
      "can_cancel": true,
      "can_generate_report": false
    }
  }
}
```

---

## 29.4 Cancel Scan

```http
POST /api/v1/scans/{scan_id}/cancel/
```

Authentication:

```text
Required
```

Request:

```json
{
  "reason": "user_requested"
}
```

Eligible states:

```text
queued
validating
running
```

Success:

```text
202 Accepted
```

Response:

```json
{
  "data": {
    "id": "scan-uuid",
    "status": "cancelling",
    "cancellation_requested_at": "2026-08-02T15:35:00Z"
  }
}
```

The worker must check persistent cancellation state between operations.

Cancelling a terminal scan should return:

```text
409 Conflict
```

Example code:

```text
scan_not_cancellable
```

---

## 29.5 Retry Scan

```http
POST /api/v1/scans/{scan_id}/retry/
```

Authentication:

```text
Required
```

Required header:

```http
Idempotency-Key: <unique-value>
```

Retry creates a new scan record.

It must not reuse the original scan record.

Retry is permitted only when:

- The original failure is retryable.
- The target remains eligible.
- The scope remains valid or an approved replacement is selected.
- The profile remains available.
- Current quotas permit the operation.

---

## 29.6 Scan Events

```http
GET /api/v1/scans/{scan_id}/events/
```

Authentication:

```text
Required
```

Supported query parameters:

```text
after_sequence
level
page_size
```

Example:

```http
GET /api/v1/scans/{scan_id}/events/?after_sequence=25&page_size=50
```

Response:

```json
{
  "data": [
    {
      "id": "event-uuid",
      "sequence_number": 26,
      "event_type": "detector.completed",
      "level": "info",
      "message": "Security header analysis completed.",
      "metadata": {
        "detector_key": "security_headers"
      },
      "created_at": "2026-08-02T15:31:00Z"
    }
  ],
  "next_after_sequence": 26
}
```

Events must not contain:

- Raw credentials.
- Full cookies.
- Authorization headers.
- Verification tokens.
- Full response bodies.
- Internal stack traces.

---

# 30. Scan Progress Polling

The frontend will initially poll:

```http
GET /api/v1/scans/{scan_id}/
```

Recommended behavior:

- Poll every two to five seconds while active.
- Stop when the scan reaches a terminal state.
- Back off after repeated network failures.
- Avoid concurrent duplicate polling.
- Pause or slow polling when the page is hidden where appropriate.

Terminal states:

```text
cancelled
completed
completed_with_warnings
failed
expired
```

---

# 31. Finding Endpoints

---

## 31.1 List Findings for Scan

```http
GET /api/v1/scans/{scan_id}/findings/
```

Authentication:

```text
Required
```

Supported filters:

```text
severity
confidence
validation_status
review_status
detector_key
category
```

Supported ordering:

```text
severity
confidence
detected_at
created_at
```

Response:

```json
{
  "data": [
    {
      "id": "finding-uuid",
      "scan_id": "scan-uuid",
      "detector_key": "security_headers",
      "detector_version": "1.0.0",
      "category": "security_configuration",
      "title": "Content Security Policy Header Missing",
      "severity": "medium",
      "confidence": "high",
      "validation_status": "confirmed",
      "affected_location": "https://example.com/",
      "description": "The response did not include a Content-Security-Policy header.",
      "impact": "The absence of this policy may reduce browser-side protection against some injection attacks.",
      "recommendation": "Define and test a restrictive Content Security Policy appropriate for the application.",
      "evidence_summary": "The approved response headers did not contain Content-Security-Policy.",
      "review_status": "unreviewed",
      "review_note": null,
      "detected_at": "2026-08-02T15:31:00Z",
      "created_at": "2026-08-02T15:31:01Z"
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total_items": 1,
    "total_pages": 1,
    "next": null,
    "previous": null
  }
}
```

---

## 31.2 Get Finding

```http
GET /api/v1/findings/{finding_id}/
```

Authentication:

```text
Required
```

Response may include sanitized evidence.

It must not include prohibited secrets.

---

## 31.3 List Finding Evidence

```http
GET /api/v1/findings/{finding_id}/evidence/
```

Authentication:

```text
Required
```

Response:

```json
{
  "data": [
    {
      "id": "evidence-uuid",
      "evidence_type": "http_headers",
      "payload": {
        "present_headers": [
          "content-type",
          "x-content-type-options"
        ],
        "missing_headers": [
          "content-security-policy"
        ]
      },
      "created_at": "2026-08-02T15:31:01Z"
    }
  ]
}
```

Evidence payloads must already be sanitized before storage.

---

## 31.4 Review Finding

```http
PATCH /api/v1/findings/{finding_id}/review/
```

Authentication:

```text
Required
```

Request:

```json
{
  "review_status": "false_positive",
  "review_note": "The header is applied by an upstream gateway not represented in this controlled response."
}
```

Allowed review statuses:

```text
unreviewed
accepted
false_positive
remediated
risk_accepted
needs_review
```

The review operation must not modify:

- Original severity.
- Original confidence.
- Original validation status.
- Original evidence.
- Detector identity.
- Detection timestamp.

Success:

```text
200 OK
```

---

# 32. Report Endpoints

---

## 32.1 List Reports

```http
GET /api/v1/reports/
```

Authentication:

```text
Required
```

Supported filters:

```text
status
scan_id
created_after
created_before
```

Only reports owned by the authenticated user may appear.

---

## 32.2 Generate Report

```http
POST /api/v1/scans/{scan_id}/reports/
```

Authentication:

```text
Required
```

Required header:

```http
Idempotency-Key: <unique-value>
```

Request:

```json
{
  "format": "pdf"
}
```

Eligible scans:

```text
completed
completed_with_warnings
cancelled
```

Cancelled scans may generate a clearly marked partial report when approved.

Success:

```text
202 Accepted
```

Response:

```json
{
  "data": {
    "id": "report-uuid",
    "scan_id": "scan-uuid",
    "version": 1,
    "status": "queued",
    "format": "pdf",
    "status_url": "/api/v1/reports/report-uuid/"
  }
}
```

---

## 32.3 Get Report

```http
GET /api/v1/reports/{report_id}/
```

Authentication:

```text
Required
```

Response:

```json
{
  "data": {
    "id": "report-uuid",
    "scan_id": "scan-uuid",
    "version": 1,
    "status": "completed",
    "mime_type": "application/pdf",
    "file_size_bytes": 245870,
    "checksum_sha256": "sha256-value",
    "generator_version": "1.0.0",
    "generated_at": "2026-08-02T15:40:00Z",
    "expires_at": null,
    "download_count": 0,
    "last_downloaded_at": null,
    "created_at": "2026-08-02T15:39:00Z"
  }
}
```

The response must not expose:

- Storage key.
- Storage bucket name.
- Internal file path.
- Storage credentials.

---

## 32.4 Download Report

```http
GET /api/v1/reports/{report_id}/download/
```

Authentication:

```text
Required
```

Success:

```text
200 OK
```

Headers:

```http
Content-Type: application/pdf
Content-Disposition: attachment; filename="security-report-<report-id>.pdf"
Cache-Control: private, no-store
```

The backend will authorize the user before accessing private storage.

The first version will stream the file through the protected backend endpoint.

Direct public storage paths are prohibited.

---

## 32.5 Delete Report

```http
DELETE /api/v1/reports/{report_id}/
```

Authentication:

```text
Required
```

Behavior:

- Mark report as deleted.
- Remove or queue removal of the private storage object.
- Record an audit event.
- Preserve required security metadata according to retention policy.

Success:

```text
204 No Content
```

---

# 33. Dashboard Endpoint

---

## 33.1 User Dashboard Summary

```http
GET /api/v1/dashboard/summary/
```

Authentication:

```text
Required
```

Response:

```json
{
  "data": {
    "targets": {
      "total": 5,
      "verified": 3,
      "pending_verification": 1,
      "disabled": 1
    },
    "scans": {
      "total": 42,
      "queued": 1,
      "running": 1,
      "completed": 35,
      "completed_with_warnings": 3,
      "failed": 2
    },
    "findings": {
      "critical": 0,
      "high": 2,
      "medium": 10,
      "low": 18,
      "informational": 25
    },
    "recent_scans": [],
    "generated_at": "2026-08-02T15:30:00Z"
  }
}
```

Dashboard data must contain only the current user's resources.

Cached dashboard data must never bypass authorization.

---

# 34. Administrative API

Administrative endpoints use:

```text
/api/v1/admin/
```

They are separate from Django's built-in administrative interface.

Every administrative action must:

- Require administrator authorization.
- Be audited.
- Use safe error responses.
- Avoid unnecessary access to user secrets.
- Support stronger authentication controls where configured.

---

## 34.1 List Users

```http
GET /api/v1/admin/users/
```

Authentication:

```text
Administrator required
```

Supported filters:

```text
account_status
role
email_verified
created_after
created_before
```

Passwords and token digests must never be returned.

---

## 34.2 Get User

```http
GET /api/v1/admin/users/{user_id}/
```

Authentication:

```text
Administrator required
```

The response should contain only information required for administration.

---

## 34.3 Suspend User

```http
POST /api/v1/admin/users/{user_id}/suspend/
```

Authentication:

```text
Administrator required
```

Required header:

```http
Idempotency-Key: <unique-value>
```

Request:

```json
{
  "reason_code": "scanner_abuse",
  "note": "Safe administrative note."
}
```

Suspension must:

- Block new authentication refreshes.
- Revoke active sessions where required.
- Prevent new scans.
- Prevent new reports.
- Trigger review of queued scans.
- Create an audit event.

---

## 34.4 Reactivate User

```http
POST /api/v1/admin/users/{user_id}/reactivate/
```

Authentication:

```text
Administrator required
```

The endpoint must not automatically re-enable blocked targets.

---

## 34.5 Block Target

```http
POST /api/v1/admin/targets/{target_id}/block/
```

Authentication:

```text
Administrator required
```

Request:

```json
{
  "reason_code": "authorization_concern",
  "note": "Safe administrative note."
}
```

Blocking must:

- Prevent new scans.
- Prevent queued scans from starting.
- Trigger cancellation review for running scans.
- Revoke active target eligibility.
- Create an audit event.

---

## 34.6 Unblock Target

```http
POST /api/v1/admin/targets/{target_id}/unblock/
```

Authentication:

```text
Administrator required
```

Unblocking should normally require re-verification.

---

## 34.7 List Audit Logs

```http
GET /api/v1/admin/audit-logs/
```

Authentication:

```text
Administrator required
```

Supported filters:

```text
actor_id
actor_type
action
resource_type
resource_id
outcome
scan_id
created_after
created_before
```

Audit metadata must already be sanitized.

---

## 34.8 Disable Scan Creation Globally

```http
POST /api/v1/admin/system/scanning/disable/
```

Authentication:

```text
Administrator required
```

Required header:

```http
Idempotency-Key: <unique-value>
```

Request:

```json
{
  "reason_code": "security_incident",
  "disable_active_scans": true,
  "disable_passive_scans": true
}
```

This is an emergency control.

It must create a high-priority audit event.

---

## 34.9 Enable Scan Creation Globally

```http
POST /api/v1/admin/system/scanning/enable/
```

Authentication:

```text
Administrator required
```

Re-enabling should require:

- Confirmed system health.
- Approved administrative permission.
- Audit event.
- Incident review when applicable.

---

## 34.10 System Status

```http
GET /api/v1/admin/system/status/
```

Authentication:

```text
Administrator required
```

Response may include:

- Scan creation enabled state.
- Active profiles enabled state.
- Queue health summary.
- Worker health summary.
- Storage health summary.
- Safe error counts.

It must not include:

- Credentials.
- Connection strings.
- Internal hostnames unnecessarily.
- Secret environment values.

---

# 35. Common Error Codes

The API should support stable codes including:

```text
authentication_required
invalid_credentials
access_token_expired
refresh_session_invalid
refresh_session_revoked
csrf_failed
account_inactive
account_suspended
email_not_verified
permission_denied
resource_not_found
validation_error
rate_limit_exceeded
idempotency_key_required
idempotency_key_reused
duplicate_resource
invalid_state_transition
target_not_verified
target_verification_expired
target_disabled
target_blocked
target_deleted
target_not_owned
scope_not_active
scope_not_owned
scope_target_mismatch
scope_violation
scan_profile_unavailable
active_scanning_disabled
active_authorization_required
scan_limit_reached
target_concurrency_limit
scan_not_cancellable
scan_already_terminal
scan_queue_unavailable
report_not_ready
report_expired
report_storage_unavailable
service_unavailable
internal_error
```

Error messages may evolve, but machine-readable error codes should remain stable within API version `v1`.

---

# 36. URL Validation Errors

Target creation may return codes such as:

```text
unsupported_url_scheme
url_credentials_not_allowed
hostname_required
invalid_hostname
unsupported_port
invalid_url_encoding
url_too_long
duplicate_target
```

Detailed internal SSRF classification should not be exposed unnecessarily.

---

# 37. Scanner Security Errors

Safe user-facing scanner errors may include:

```text
destination_not_allowed
redirect_outside_scope
redirect_limit_exceeded
response_size_limit_exceeded
connection_timeout
read_timeout
tls_validation_failed
dns_resolution_failed
request_budget_exceeded
scan_time_limit_exceeded
scan_cancelled
```

The API must not return internal resolver or network-layout details that could expose infrastructure.

---

# 38. CORS Policy

Production CORS configuration must:

- Allow only approved frontend origins.
- Avoid wildcard origins for authenticated requests.
- Restrict approved methods.
- Restrict approved request headers.
- Support credentials only when required.
- Avoid reflecting arbitrary origins.
- Be environment specific.

Example approved origins may include:

```text
https://app.example.com
```

Local development origins will be configured separately.

---

# 39. CSRF Policy

CSRF protection is mandatory for cookie-authenticated operations.

The API must not disable CSRF globally merely because other endpoints use bearer access tokens.

Cookie-based refresh and logout endpoints require CSRF validation.

---

# 40. Caching Policy

Authenticated security-sensitive responses should normally use:

```http
Cache-Control: no-store
```

Public low-sensitivity configuration may use controlled caching.

The following must not be served from an authorization-blind shared cache:

- User profile.
- Targets.
- Scans.
- Findings.
- Evidence.
- Reports.
- Audit logs.
- Administrative status.

---

# 41. API Logging

API logs should include safe fields such as:

```text
request_id
method
route_name
status_code
duration_ms
authenticated_user_id
resource_id
rate_limit_result
```

Logs must not contain:

- Request passwords.
- Access tokens.
- Refresh credentials.
- Authorization headers.
- Full cookies.
- Verification tokens.
- Raw report content.
- Full finding evidence.
- API keys.
- Database URLs.

---

# 42. Audit Integration

Sensitive API operations must create audit events.

Examples:

```text
account.registered
account.login_succeeded
account.login_failed
account.password_changed
target.created
target.disabled
target.deleted
verification.created
verification.succeeded
verification.failed
scope.created
scope.activated
scan.created
scan.cancel_requested
report.requested
report.downloaded
admin.user_suspended
admin.target_blocked
admin.scanning_disabled
```

Critical state changes and their audit events should be committed in the same transaction where practical.

---

# 43. API Versioning

The first API version is:

```text
v1
```

Breaking changes require:

- A new API version.
- Migration documentation.
- Compatibility period where practical.
- Updated OpenAPI specification.
- Updated frontend client.

Non-breaking additions may include:

- New optional response fields.
- New endpoints.
- New optional filters.
- New error codes.

Clients must ignore unknown optional response fields.

---

# 44. OpenAPI Documentation

The backend should generate an OpenAPI specification.

Planned documentation paths:

```text
/api/schema/
/api/docs/
```

Production documentation access may be restricted.

The OpenAPI specification must document:

- Request schemas.
- Response schemas.
- Authentication requirements.
- Status codes.
- Error schemas.
- Pagination.
- Filtering.
- Idempotency requirements.
- Rate-limit behavior.

The generated schema must not expose secret configuration.

---

# 45. API Security Tests

Tests must verify:

- Registration field restrictions.
- Generic login errors.
- Access-token expiration.
- Refresh rotation.
- Refresh revocation.
- Logout.
- CSRF enforcement.
- Cross-user target denial.
- Cross-user scan denial.
- Cross-user finding denial.
- Cross-user report denial.
- Administrator permission boundaries.
- Target URL validation.
- Target verification ownership.
- Scope ownership.
- Scan creation state checks.
- Active-scan verification requirement.
- Active-scan confirmation requirement.
- Idempotency.
- Rate limits.
- Scan cancellation.
- Report authorization.
- Error-response redaction.
- Audit-event creation.

---

# 46. API Integration Tests

Integration tests should cover:

1. Register user.
2. Verify email.
3. Login.
4. Refresh access.
5. Create target.
6. Create verification.
7. Complete verification using a controlled fixture.
8. Create scope.
9. Activate scope.
10. List scan profiles.
11. Start passive scan.
12. Poll scan progress.
13. Read scan events.
14. Read findings.
15. Review finding.
16. Generate report.
17. Download report.
18. Logout.
19. Verify access is rejected afterward.

Tests must not scan arbitrary public systems.

---

# 47. Accepted API Decisions

1. The API base path is `/api/v1/`.
2. JSON is used for normal request and response bodies.
3. Public resource identifiers use UUIDs.
4. Long-running operations return `202 Accepted`.
5. Access credentials are short-lived.
6. Refresh credentials use secure `HttpOnly` cookies.
7. Cookie-authenticated operations require CSRF protection.
8. Access tokens should remain in frontend memory.
9. List endpoints use standardized pagination.
10. Error responses use stable machine-readable codes.
11. Sensitive create operations use idempotency keys.
12. Scan creation references stored target, scope, and profile IDs.
13. Scan creation does not accept arbitrary target URLs.
14. Verification tokens are returned only when initially created.
15. Raw verification tokens are never returned in later reads.
16. Scan events are retrieved using polling in the first version.
17. Reports are downloaded through an authorized backend endpoint.
18. Direct public report storage URLs are prohibited in the first version.
19. Administrative endpoints use a dedicated API namespace.
20. Every sensitive administrative operation is audited.
21. CORS is restricted to approved origins.
22. API logs exclude secrets and sensitive request content.
23. Codex, ChatGPT, Claude, and other AI coding agents are development tools only.
24. The production API does not require an AI-provider API key for its core functions.
25. All target-facing network requests are executed by backend workers through the Safe Transport Gateway, not through API views.

---

# 48. Pending API Decisions

The following remain open:

1. Final authentication library.
2. Final access-token lifetime.
3. Final refresh-session lifetime.
4. Final cookie names.
5. Final CSRF cookie and header names.
6. Exact registration rate limits.
7. Exact login rate limits.
8. Exact verification rate limits.
9. Exact scan quotas.
10. Exact report quotas.
11. Exact maximum page sizes.
12. Whether selected endpoints use cursor pagination later.
13. Whether Server-Sent Events are introduced after polling.
14. Whether temporary signed report links are added later.
15. Whether email-change endpoints are included in the first release.
16. Whether in-application notifications are included in the first release.
17. Exact administrative multi-factor authentication implementation.
18. Exact OpenAPI generation package.
19. Exact API deprecation policy.
20. Exact terms and privacy-policy versions.

---

# 49. Acceptance Criteria

This API specification is accepted when:

- API conventions are defined.
- Authentication behavior is defined.
- Refresh and logout behavior are defined.
- CSRF requirements are defined.
- Request and response formats are defined.
- Error structure is defined.
- Pagination is defined.
- Filtering and ordering rules are defined.
- Idempotency behavior is defined.
- Rate-limit behavior is defined.
- User endpoints are defined.
- Target endpoints are defined.
- Verification endpoints are defined.
- Scope endpoints are defined.
- Scan-profile endpoints are defined.
- Scan endpoints are defined.
- Scan-event endpoints are defined.
- Finding endpoints are defined.
- Report endpoints are defined.
- Dashboard endpoint is defined.
- Administrative endpoints are defined.
- Ownership requirements are defined.
- Security and logging requirements are defined.
- Testing requirements are defined.
- Accepted and pending decisions are recorded.

---

# 50. Next Document

The next planning document will be:

```text
docs/TEST_STRATEGY.md
```

It will define:

- Testing principles.
- Test environments.
- Unit tests.
- Integration tests.
- API tests.
- Database tests.
- Scanner transport tests.
- SSRF tests.
- Worker tests.
- Frontend tests.
- End-to-end tests.
- Security regression tests.
- Test fixtures.
- Continuous integration.
- Coverage expectations.
- Release gates.
