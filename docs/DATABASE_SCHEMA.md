# Authorized Web Security Scanner

## Database Schema

**Document Version:** 0.1  
**Project Status:** Planning  
**Project Owner:** X  
**Repository:** `authorized-web-security-scanner`

**Related Documents:**

- `PROJECT_CHARTER.md`
- `docs/REQUIREMENTS.md`
- `docs/SECURITY_MODEL.md`
- `docs/ARCHITECTURE.md`

---

# 1. Purpose

This document defines the planned PostgreSQL database schema for the Authorized Web Security Scanner.

It specifies:

- Database entities.
- Fields and data types.
- Primary keys.
- Foreign keys.
- Relationships.
- Constraints.
- Indexes.
- Canonical state values.
- Immutable scan snapshots.
- Data ownership.
- Deletion behavior.
- Retention support.
- Audit relationships.
- Security requirements.

This document defines the logical database model. Exact Django migration syntax will be created during implementation.

---

# 2. Database Technology

The primary relational database will be:

```text
PostgreSQL
```

Django ORM will be the normal database-access layer.

Raw SQL may be used only when:

- Django ORM cannot express the required operation safely.
- The query is parameterized.
- The query is reviewed.
- Automated tests cover the behavior.
- The reason is documented.

Redis is not the authoritative database.

Redis may store:

- Celery queue messages.
- Short-lived locks.
- Rate-limit state.
- Temporary cache entries.

Permanent application state must be stored in PostgreSQL or approved private file storage.

---

# 3. General Database Conventions

## 3.1 Primary Keys

Public domain entities will use UUID primary keys.

Recommended Django field:

```python
models.UUIDField(
    primary_key=True,
    default=uuid.uuid4,
    editable=False,
)
```

Benefits include:

- Reduced predictable identifier enumeration.
- Safe public API identifiers.
- Easier identifier generation across services.
- Lower collision risk.

UUIDs do not replace authorization checks.

---

## 3.2 Timestamps

Persistent domain entities should normally include:

```text
created_at
updated_at
```

PostgreSQL type:

```text
timestamp with time zone
```

All stored timestamps must use UTC.

The frontend may convert UTC timestamps to the user's local timezone.

---

## 3.3 Canonical Values

Database enum-like values will use lowercase snake case.

Examples:

```text
pending_verification
completed_with_warnings
informational
risk_accepted
```

Frontend labels may use title case.

---

## 3.4 Text Length

User-controlled text must have explicit length limits.

Long unrestricted text should be avoided unless required.

Examples:

- Names: limited `varchar`.
- Error messages: limited text.
- Audit metadata: size-limited JSON.
- Evidence excerpts: size-limited text.
- Full target response bodies: not stored.

---

## 3.5 JSON Data

PostgreSQL `jsonb` may be used for:

- Immutable snapshots.
- Sanitized evidence.
- Safe audit metadata.
- Detector configuration.
- Scope path lists.
- Allowed methods.
- Structured progress metadata.

JSON must not replace relational fields that require:

- Foreign keys.
- Frequent filtering.
- Uniqueness.
- Strong constraints.
- Ownership enforcement.

---

## 3.6 Database Ownership

Every user-owned resource must have a direct or indirect ownership path.

Examples:

```text
Target.owner_id → User.id
Scan.requested_by_id → User.id
Finding.scan_id → Scan.requested_by_id
Report.owner_id → User.id
```

Backend queries must enforce ownership.

---

# 4. High-Level Entity Diagram

```mermaid
erDiagram
    USER ||--o{ ACCOUNT_TOKEN : owns
    USER ||--o{ AUTH_SESSION : owns
    USER ||--o{ TARGET : owns
    USER ||--o{ SCAN : requests
    USER ||--o{ REPORT : owns
    USER ||--o{ AUDIT_LOG : acts

    TARGET ||--o{ TARGET_VERIFICATION : has
    TARGET ||--o{ SCAN_SCOPE : has
    TARGET ||--o{ SCAN : scanned_by

    SCAN_PROFILE ||--o{ SCAN_PROFILE_DETECTOR : contains
    DETECTOR ||--o{ SCAN_PROFILE_DETECTOR : belongs_to

    SCAN_PROFILE ||--o{ SCAN : configures
    SCAN_SCOPE ||--o{ SCAN : limits

    SCAN ||--o{ SCAN_EVENT : produces
    SCAN ||--o{ FINDING : produces
    SCAN ||--o{ REPORT : generates

    FINDING ||--o{ FINDING_EVIDENCE : contains
```

---

# 5. User Table

## 5.1 Table Name

Logical name:

```text
users
```

Suggested Django model:

```text
accounts.User
```

The application must use a custom user model from the first migration.

---

## 5.2 Fields

| Field | Type | Null | Notes |
|---|---|---:|---|
| `id` | UUID | No | Primary key |
| `username` | varchar(150) | No | User-visible identifier |
| `email` | varchar(254) | No | Login and communication address |
| `password` | varchar(128) | No | Django-generated password hash |
| `role` | varchar(20) | No | `user` or `admin` |
| `account_status` | varchar(30) | No | Current account state |
| `email_verified_at` | timestamptz | Yes | Email verification timestamp |
| `terms_accepted_at` | timestamptz | Yes | Authorized-use terms acceptance |
| `terms_version` | varchar(30) | Yes | Accepted terms version |
| `last_login` | timestamptz | Yes | Managed by authentication system |
| `is_staff` | boolean | No | Django administrative access |
| `is_superuser` | boolean | No | Restricted emergency administration |
| `is_active` | boolean | No | Django compatibility status |
| `deletion_requested_at` | timestamptz | Yes | User deletion request |
| `anonymized_at` | timestamptz | Yes | Account anonymization timestamp |
| `created_at` | timestamptz | No | Creation time |
| `updated_at` | timestamptz | No | Last update time |

---

## 5.3 Role Values

```text
user
admin
```

A role must never be writable through normal registration or profile endpoints.

---

## 5.4 Account Status Values

```text
pending_verification
active
suspended
disabled
deletion_pending
anonymized
```

---

## 5.5 Constraints

Required constraints:

- Email must be unique case-insensitively.
- Username must be unique case-insensitively.
- `role` must use an approved value.
- `account_status` must use an approved value.
- `terms_accepted_at` is required before scan creation.
- An anonymized account must not remain active.

Suggested PostgreSQL uniqueness behavior:

```text
UNIQUE LOWER(email)
UNIQUE LOWER(username)
```

---

## 5.6 Indexes

Required indexes:

```text
LOWER(email)
LOWER(username)
account_status
role
created_at
```

---

# 6. Account Token Table

## 6.1 Purpose

Stores single-use account workflow tokens.

Supported purposes:

- Email verification.
- Password reset.
- Email-change confirmation.

Raw tokens must not be stored.

Only a cryptographic digest of each token may be stored.

---

## 6.2 Table Name

```text
account_tokens
```

Suggested Django model:

```text
accounts.AccountToken
```

---

## 6.3 Fields

| Field | Type | Null | Notes |
|---|---|---:|---|
| `id` | UUID | No | Primary key |
| `user_id` | UUID | No | Foreign key to `users` |
| `purpose` | varchar(30) | No | Token purpose |
| `token_digest` | char(64) | No | SHA-256 or approved digest |
| `expires_at` | timestamptz | No | Expiration |
| `used_at` | timestamptz | Yes | Single-use completion |
| `revoked_at` | timestamptz | Yes | Manual invalidation |
| `attempt_count` | integer | No | Defaults to zero |
| `created_at` | timestamptz | No | Creation time |

---

## 6.4 Purpose Values

```text
verify_email
reset_password
confirm_email_change
```

---

## 6.5 Constraints

- `token_digest` must be unique.
- `attempt_count` must be zero or greater.
- An expired, used, or revoked token must not be accepted.
- Raw tokens must never appear in this table.
- A user may have only a limited number of active tokens per purpose.

---

## 6.6 Deletion Behavior

```text
User deletion → CASCADE
```

Account tokens are temporary operational records.

---

# 7. Authentication Session Table

## 7.1 Purpose

Represents revocable authentication refresh sessions.

This table stores session metadata, not raw refresh tokens.

The final authentication package may manage some implementation details, but it must provide equivalent security behavior.

---

## 7.2 Table Name

```text
auth_sessions
```

Suggested Django model:

```text
accounts.AuthSession
```

---

## 7.3 Fields

| Field | Type | Null | Notes |
|---|---|---:|---|
| `id` | UUID | No | Session identifier |
| `user_id` | UUID | No | Foreign key to `users` |
| `credential_digest` | char(64) | No | Digest of revocable credential identifier |
| `created_at` | timestamptz | No | Session creation |
| `last_used_at` | timestamptz | Yes | Latest successful refresh |
| `expires_at` | timestamptz | No | Session expiration |
| `revoked_at` | timestamptz | Yes | Revocation timestamp |
| `revoke_reason` | varchar(100) | Yes | Safe reason code |
| `ip_address` | inet | Yes | Safe source address |
| `user_agent` | varchar(500) | Yes | Length-limited client metadata |

---

## 7.4 Constraints

- `credential_digest` must be unique.
- Expiration must be later than creation.
- Revoked sessions must not issue new access credentials.
- Suspended or disabled users must not refresh sessions.

---

## 7.5 Indexes

```text
user_id
expires_at
revoked_at
credential_digest
```

---

# 8. Target Table

## 8.1 Table Name

```text
targets
```

Suggested Django model:

```text
targets.Target
```

---

## 8.2 Fields

| Field | Type | Null | Notes |
|---|---|---:|---|
| `id` | UUID | No | Primary key |
| `owner_id` | UUID | No | Foreign key to `users` |
| `name` | varchar(120) | No | User-visible name |
| `description` | varchar(1000) | Yes | Optional description |
| `original_url` | text | No | User-submitted URL |
| `normalized_url` | text | No | Canonical target URL |
| `scheme` | varchar(10) | No | `https` or approved `http` |
| `hostname` | varchar(253) | No | Normalized hostname |
| `port` | integer | No | Approved destination port |
| `status` | varchar(30) | No | Target state |
| `verified_at` | timestamptz | Yes | Latest successful verification |
| `verification_expires_at` | timestamptz | Yes | Verification expiration |
| `blocked_reason_code` | varchar(100) | Yes | Safe administrative reason |
| `disabled_at` | timestamptz | Yes | User or administrator disable time |
| `deleted_at` | timestamptz | Yes | Soft deletion timestamp |
| `created_at` | timestamptz | No | Creation time |
| `updated_at` | timestamptz | No | Last update time |

---

## 8.3 Scheme Values

```text
https
http
```

`http` may be restricted by environment or administrator configuration.

---

## 8.4 Target Status Values

```text
pending_verification
verified
verification_expired
disabled
blocked
deleted
```

---

## 8.5 Constraints

- `port` must be between 1 and 65535.
- Initial approved ports should normally be 80 or 443.
- Embedded URL credentials are prohibited.
- Unsupported schemes are prohibited.
- Fragments must not be stored in `normalized_url`.
- Deleted targets cannot start scans.
- Blocked targets cannot start scans.
- A target marked `verified` must have `verified_at`.
- A target owned by one user must not be visible to another user.

Optional uniqueness rule:

```text
UNIQUE(owner_id, normalized_url) WHERE deleted_at IS NULL
```

This prevents duplicate active targets for the same user.

---

## 8.6 Indexes

```text
owner_id
status
hostname
created_at
(owner_id, status)
(owner_id, hostname)
```

---

## 8.7 Deletion Behavior

Normal user deletion is soft deletion.

The target record remains until its related scans and retention obligations can be resolved.

Hard deletion may occur only through an approved retention-cleanup process.

---

# 9. Target Verification Table

## 9.1 Table Name

```text
target_verifications
```

Suggested Django model:

```text
verifications.TargetVerification
```

---

## 9.2 Fields

| Field | Type | Null | Notes |
|---|---|---:|---|
| `id` | UUID | No | Primary key |
| `target_id` | UUID | No | Foreign key to `targets` |
| `requested_by_id` | UUID | No | Foreign key to `users` |
| `method` | varchar(30) | No | Verification method |
| `status` | varchar(20) | No | Verification state |
| `token_digest` | char(64) | No | Digest of verification token |
| `token_hint` | varchar(20) | Yes | Non-sensitive display hint |
| `instructions_version` | varchar(30) | No | Verification format version |
| `expires_at` | timestamptz | No | Verification-token expiration |
| `attempt_count` | integer | No | Defaults to zero |
| `maximum_attempts` | integer | No | Configured attempt limit |
| `last_attempt_at` | timestamptz | Yes | Most recent attempt |
| `verified_at` | timestamptz | Yes | Successful verification |
| `revoked_at` | timestamptz | Yes | Revocation timestamp |
| `failure_code` | varchar(100) | Yes | Safe failure code |
| `created_at` | timestamptz | No | Creation time |
| `updated_at` | timestamptz | No | Last update time |

---

## 9.3 Verification Method Values

```text
dns_txt
http_file
html_meta
manual_admin
```

`manual_admin` is optional and must be audited.

---

## 9.4 Verification Status Values

```text
pending
checking
verified
failed
expired
revoked
```

---

## 9.5 Constraints

- `token_digest` must be unique.
- Raw verification tokens must not be stored.
- `attempt_count` must be zero or greater.
- `maximum_attempts` must be greater than zero.
- `attempt_count` must not exceed the configured maximum without changing state.
- A `verified` record must contain `verified_at`.
- An expired or revoked record cannot verify a target.
- Verification requests must still pass Safe Transport Gateway controls.

---

## 9.6 Indexes

```text
target_id
requested_by_id
status
expires_at
token_digest
(target_id, status)
```

---

## 9.7 Deletion Behavior

```text
Target hard deletion → CASCADE
User hard deletion → PROTECT or approved anonymization workflow
```

Normal target deletion remains soft deletion.

---

# 10. Scan Scope Table

## 10.1 Purpose

Defines the exact area and limits approved for scanning.

Scope records are versioned.

A scan uses an immutable scope snapshot even if the active scope changes later.

---

## 10.2 Table Name

```text
scan_scopes
```

Suggested Django model:

```text
targets.ScanScope
```

---

## 10.3 Fields

| Field | Type | Null | Notes |
|---|---|---:|---|
| `id` | UUID | No | Primary key |
| `target_id` | UUID | No | Foreign key to `targets` |
| `created_by_id` | UUID | No | Foreign key to `users` |
| `version` | integer | No | Increasing target scope version |
| `allowed_hostname` | varchar(253) | No | Exact normalized hostname |
| `allow_subdomains` | boolean | No | Defaults to false |
| `allowed_paths` | jsonb | No | Validated path array |
| `excluded_paths` | jsonb | No | Validated path array |
| `allowed_ports` | jsonb | No | Validated integer array |
| `maximum_requests` | integer | No | Request budget |
| `maximum_duration_seconds` | integer | No | Total scan time budget |
| `maximum_concurrency` | integer | No | Outbound concurrency limit |
| `maximum_redirects` | integer | No | Redirect budget |
| `maximum_response_bytes` | bigint | No | Compressed response limit |
| `maximum_decompressed_bytes` | bigint | No | Decompressed content limit |
| `is_active` | boolean | No | Active scope flag |
| `archived_at` | timestamptz | Yes | Archive timestamp |
| `created_at` | timestamptz | No | Creation time |

---

## 10.4 Constraints

- `version` must be greater than zero.
- `maximum_requests` must be greater than zero.
- `maximum_duration_seconds` must be greater than zero.
- `maximum_concurrency` must be greater than zero.
- `maximum_redirects` must be zero or greater.
- Response limits must be greater than zero.
- `allowed_hostname` must match the target or an explicitly approved scope rule.
- `allowed_paths`, `excluded_paths`, and `allowed_ports` must pass application validation.
- Only one active scope version may exist per target.

Suggested partial unique constraint:

```text
UNIQUE(target_id) WHERE is_active = true
```

Suggested version constraint:

```text
UNIQUE(target_id, version)
```

---

## 10.5 Indexes

```text
target_id
is_active
(target_id, version)
```

---

## 10.6 Deletion Behavior

Scope versions referenced by retained scans must not be hard deleted.

They may be archived.

The scan also stores a complete immutable JSON snapshot of the scope.

---

# 11. Detector Table

## 11.1 Purpose

Defines scanner detectors recognized by the platform.

Detector implementation code remains in the application repository.

The database stores detector identity, version, safety classification, and limits.

---

## 11.2 Table Name

```text
detectors
```

Suggested Django model:

```text
scan_profiles.Detector
```

---

## 11.3 Fields

| Field | Type | Null | Notes |
|---|---|---:|---|
| `id` | UUID | No | Primary key |
| `detector_key` | varchar(100) | No | Stable code identifier |
| `name` | varchar(150) | No | User-visible name |
| `version` | varchar(30) | No | Detector implementation version |
| `scan_type` | varchar(20) | No | Passive or active |
| `status` | varchar(20) | No | Detector availability |
| `maximum_requests` | integer | No | Detector request budget |
| `maximum_duration_seconds` | integer | No | Detector time budget |
| `allowed_methods` | jsonb | No | Approved HTTP method array |
| `configuration_schema` | jsonb | No | Safe configuration definition |
| `requires_verified_target` | boolean | No | Active safety requirement |
| `safety_approved_at` | timestamptz | Yes | Approval timestamp |
| `created_at` | timestamptz | No | Creation time |
| `updated_at` | timestamptz | No | Last update time |

---

## 11.4 Scan Type Values

```text
passive
active
```

---

## 11.5 Detector Status Values

```text
draft
active
disabled
retired
```

---

## 11.6 Constraints

- `detector_key` and `version` must be unique together.
- Request and duration budgets must be greater than zero.
- Active detectors must require verified targets.
- An active detector cannot have status `active` without safety approval.
- Direct outbound HTTP clients are prohibited in detector implementations.
- All target-facing requests must pass through the Safe Transport Gateway.

Suggested uniqueness constraint:

```text
UNIQUE(detector_key, version)
```

---

# 12. Scan Profile Table

## 12.1 Purpose

Defines a versioned group of approved detectors and scan limits.

---

## 12.2 Table Name

```text
scan_profiles
```

Suggested Django model:

```text
scan_profiles.ScanProfile
```

---

## 12.3 Fields

| Field | Type | Null | Notes |
|---|---|---:|---|
| `id` | UUID | No | Primary key |
| `name` | varchar(120) | No | User-visible profile name |
| `slug` | varchar(100) | No | Stable API identifier |
| `version` | integer | No | Profile version |
| `scan_type` | varchar(20) | No | Passive or active |
| `status` | varchar(20) | No | Profile availability |
| `description` | varchar(1000) | Yes | Safe description |
| `requires_verified_target` | boolean | No | Verification rule |
| `maximum_requests` | integer | No | Profile request budget |
| `maximum_duration_seconds` | integer | No | Profile time budget |
| `maximum_concurrency` | integer | No | Profile concurrency |
| `created_by_id` | UUID | Yes | Administrator creator |
| `activated_at` | timestamptz | Yes | Activation timestamp |
| `created_at` | timestamptz | No | Creation time |
| `updated_at` | timestamptz | No | Last update time |

---

## 12.4 Profile Status Values

```text
draft
active
disabled
retired
```

---

## 12.5 Constraints

- `version` must be greater than zero.
- Limits must be greater than zero.
- Active profiles must require verified targets.
- Active scan profiles must not be available before security release gates pass.
- `slug` and `version` must be unique together.

Suggested uniqueness constraint:

```text
UNIQUE(slug, version)
```

---

# 13. Scan Profile Detector Table

## 13.1 Purpose

Defines the many-to-many relationship between profiles and detectors.

---

## 13.2 Table Name

```text
scan_profile_detectors
```

Suggested Django model:

```text
scan_profiles.ScanProfileDetector
```

---

## 13.3 Fields

| Field | Type | Null | Notes |
|---|---|---:|---|
| `id` | UUID | No | Primary key |
| `scan_profile_id` | UUID | No | Foreign key to `scan_profiles` |
| `detector_id` | UUID | No | Foreign key to `detectors` |
| `execution_order` | integer | No | Stable ordering |
| `is_required` | boolean | No | Required detector flag |
| `configuration_overrides` | jsonb | No | Validated safe overrides |
| `created_at` | timestamptz | No | Creation time |

---

## 13.4 Constraints

- A detector may appear only once in a profile.
- `execution_order` must be zero or greater.
- Detector scan type must match the profile scan type.
- Overrides must conform to the detector configuration schema.

Suggested constraints:

```text
UNIQUE(scan_profile_id, detector_id)
UNIQUE(scan_profile_id, execution_order)
```

---

## 13.5 Deletion Behavior

Profiles and detectors referenced by scans should be retired rather than deleted.

Foreign keys should normally use:

```text
PROTECT
```

---

# 14. Scan Table

## 14.1 Table Name

```text
scans
```

Suggested Django model:

```text
scans.Scan
```

---

## 14.2 Fields

| Field | Type | Null | Notes |
|---|---|---:|---|
| `id` | UUID | No | Primary key |
| `target_id` | UUID | No | Foreign key to `targets` |
| `requested_by_id` | UUID | No | Foreign key to `users` |
| `scan_scope_id` | UUID | No | Foreign key to `scan_scopes` |
| `scan_profile_id` | UUID | No | Foreign key to `scan_profiles` |
| `task_id` | UUID | Yes | Celery/task correlation ID |
| `status` | varchar(40) | No | Scan state |
| `progress_percent` | smallint | No | Approximate progress |
| `current_stage` | varchar(100) | Yes | Safe stage identifier |
| `completed_checks` | integer | No | Defaults to zero |
| `total_checks` | integer | No | Planned checks |
| `request_count` | integer | No | Completed outbound requests |
| `finding_count` | integer | No | All stored findings |
| `critical_count` | integer | No | Critical findings |
| `high_count` | integer | No | High findings |
| `medium_count` | integer | No | Medium findings |
| `low_count` | integer | No | Low findings |
| `informational_count` | integer | No | Informational findings |
| `warning_count` | integer | No | Non-fatal scan warnings |
| `error_code` | varchar(100) | Yes | Safe internal category |
| `error_message` | varchar(1000) | Yes | Safe user-readable message |
| `requested_at` | timestamptz | No | Creation time |
| `queued_at` | timestamptz | Yes | Queue submission time |
| `started_at` | timestamptz | Yes | Execution start |
| `finished_at` | timestamptz | Yes | Terminal completion |
| `cancellation_requested_at` | timestamptz | Yes | Cancellation request |
| `cancelled_at` | timestamptz | Yes | Cancellation completion |
| `last_heartbeat_at` | timestamptz | Yes | Worker heartbeat |
| `target_snapshot` | jsonb | No | Immutable target snapshot |
| `scope_snapshot` | jsonb | No | Immutable scope snapshot |
| `profile_snapshot` | jsonb | No | Immutable profile snapshot |
| `authorization_snapshot` | jsonb | No | Immutable authorization record |
| `lock_version` | integer | No | Optimistic concurrency value |
| `created_at` | timestamptz | No | Record creation |
| `updated_at` | timestamptz | No | Last update |

---

## 14.3 Scan Status Values

```text
queued
validating
running
cancelling
cancelled
completed
completed_with_warnings
failed
expired
```

---

## 14.4 Terminal States

```text
cancelled
completed
completed_with_warnings
failed
expired
```

A terminal scan must never return to a non-terminal state.

---

## 14.5 Constraints

- `progress_percent` must be between 0 and 100.
- All count fields must be zero or greater.
- `completed_checks` must not exceed `total_checks`.
- `request_count` must not exceed the stored scope or profile budget.
- `task_id` must be unique when present.
- Terminal scans require `finished_at`, except when a separate cancellation timestamp is used.
- Completed scans must not contain an unresolved fatal error code.
- Active profiles require a verified target.
- Active scans require explicit authorization snapshot data.
- Scan creation and its audit record should use one database transaction.
- Immutable snapshots must not change after scan execution begins.

---

## 14.6 Immutable Target Snapshot

`target_snapshot` should include safe historical values such as:

```json
{
  "target_id": "uuid",
  "normalized_url": "https://example.com/",
  "scheme": "https",
  "hostname": "example.com",
  "port": 443,
  "verification_status": "verified",
  "verified_at": "timestamp"
}
```

---

## 14.7 Immutable Scope Snapshot

`scope_snapshot` should include:

```json
{
  "scope_id": "uuid",
  "scope_version": 1,
  "allowed_hostname": "example.com",
  "allow_subdomains": false,
  "allowed_paths": ["/"],
  "excluded_paths": ["/logout"],
  "allowed_ports": [443],
  "maximum_requests": 50,
  "maximum_duration_seconds": 300,
  "maximum_concurrency": 3,
  "maximum_redirects": 5,
  "maximum_response_bytes": 1048576
}
```

Values above are examples, not final production limits.

---

## 14.8 Immutable Profile Snapshot

`profile_snapshot` should include:

- Profile ID.
- Profile slug.
- Profile version.
- Scan type.
- Detector keys and versions.
- Request and time limits.
- Profile activation state.

---

## 14.9 Authorization Snapshot

For passive scans, the snapshot should record:

- User identity.
- Target ownership.
- Target state.
- Scope version.
- Terms version.
- Request timestamp.

For active scans, it must additionally record:

- Target verification state.
- Verification method.
- Verification timestamp.
- Explicit authorization confirmation.
- Confirmation timestamp.
- Confirmed scope.
- Active profile version.

The snapshot must not contain raw verification tokens or authentication credentials.

---

## 14.10 Indexes

```text
target_id
requested_by_id
status
requested_at
task_id
last_heartbeat_at
(requested_by_id, status)
(target_id, status)
(requested_by_id, requested_at DESC)
```

---

## 14.11 Deletion Behavior

Scans should not be deleted merely because a target is soft deleted.

Normal foreign-key behavior should preserve historical scans.

Suggested behavior:

```text
Target hard deletion → PROTECT while scans remain
User hard deletion → PROTECT or anonymization workflow
ScanScope hard deletion → PROTECT
ScanProfile hard deletion → PROTECT
```

Retention cleanup may purge a scan and its dependent records in a controlled transaction.

---

# 15. Scan Event Table

## 15.1 Table Name

```text
scan_events
```

Suggested Django model:

```text
scans.ScanEvent
```

---

## 15.2 Fields

| Field | Type | Null | Notes |
|---|---|---:|---|
| `id` | UUID | No | Primary key |
| `scan_id` | UUID | No | Foreign key to `scans` |
| `sequence_number` | integer | No | Monotonic event order |
| `event_type` | varchar(100) | No | Stable event identifier |
| `level` | varchar(20) | No | Event level |
| `message` | varchar(1000) | No | Safe user-readable message |
| `metadata` | jsonb | No | Size-limited safe metadata |
| `created_at` | timestamptz | No | Event timestamp |

---

## 15.3 Event Level Values

```text
debug
info
warning
error
security
```

`debug` events may be hidden from standard users.

---

## 15.4 Constraints

- `sequence_number` must be zero or greater.
- Sequence numbers must be unique within a scan.
- Messages must not contain secrets.
- Metadata must be redacted and size limited.
- Full target response bodies are prohibited.

Suggested constraint:

```text
UNIQUE(scan_id, sequence_number)
```

---

## 15.5 Indexes

```text
scan_id
created_at
(scan_id, sequence_number)
(scan_id, level)
```

---

## 15.6 Deletion Behavior

```text
Scan purge → CASCADE
```

---

# 16. Finding Table

## 16.1 Table Name

```text
findings
```

Suggested Django model:

```text
findings.Finding
```

---

## 16.2 Fields

| Field | Type | Null | Notes |
|---|---|---:|---|
| `id` | UUID | No | Primary key |
| `scan_id` | UUID | No | Foreign key to `scans` |
| `detector_key` | varchar(100) | No | Detector snapshot identifier |
| `detector_version` | varchar(30) | No | Detector version snapshot |
| `category` | varchar(100) | No | Security category |
| `title` | varchar(250) | No | Finding title |
| `severity` | varchar(20) | No | Risk severity |
| `confidence` | varchar(20) | No | Detection confidence |
| `validation_status` | varchar(30) | No | Evidence status |
| `affected_location` | text | Yes | Sanitized URL or component |
| `description` | text | No | Size-limited explanation |
| `impact` | text | No | Size-limited impact |
| `recommendation` | text | No | Remediation guidance |
| `evidence_summary` | text | Yes | Sanitized short evidence |
| `fingerprint` | char(64) | No | Finding deduplication digest |
| `review_status` | varchar(30) | No | User review state |
| `review_note` | varchar(2000) | Yes | User review note |
| `reviewed_by_id` | UUID | Yes | Reviewing user |
| `reviewed_at` | timestamptz | Yes | Review timestamp |
| `detected_at` | timestamptz | No | Detector timestamp |
| `created_at` | timestamptz | No | Record creation |
| `updated_at` | timestamptz | No | Last update |

---

## 16.3 Severity Values

```text
critical
high
medium
low
informational
```

---

## 16.4 Confidence Values

```text
high
medium
low
```

---

## 16.5 Validation Status Values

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

## 16.6 Review Status Values

```text
unreviewed
accepted
false_positive
remediated
risk_accepted
needs_review
```

---

## 16.7 Constraints

- Severity must use a canonical value.
- Confidence must use a canonical value.
- Validation status must use a canonical value.
- Review status must use a canonical value.
- Fingerprint must be unique within one scan.
- Review fields must not overwrite the original detector result.
- `reviewed_by_id` and `reviewed_at` should be set together.
- Evidence summaries must be sanitized.
- Credentials and raw secrets are prohibited.

Suggested constraint:

```text
UNIQUE(scan_id, fingerprint)
```

---

## 16.8 Fingerprint Composition

A finding fingerprint may be generated from:

```text
detector_key
category
normalized affected location
relevant safe evidence signature
```

The fingerprint algorithm must be versioned if its behavior changes.

---

## 16.9 Indexes

```text
scan_id
severity
confidence
validation_status
review_status
detector_key
detected_at
(scan_id, severity)
(scan_id, validation_status)
```

---

## 16.10 Deletion Behavior

```text
Scan purge → CASCADE
```

---

# 17. Finding Evidence Table

## 17.1 Table Name

```text
finding_evidence
```

Suggested Django model:

```text
findings.FindingEvidence
```

---

## 17.2 Fields

| Field | Type | Null | Notes |
|---|---|---:|---|
| `id` | UUID | No | Primary key |
| `finding_id` | UUID | No | Foreign key to `findings` |
| `evidence_type` | varchar(50) | No | Structured evidence category |
| `payload` | jsonb | No | Sanitized structured evidence |
| `content_hash` | char(64) | No | Integrity and deduplication digest |
| `redaction_version` | varchar(30) | No | Redaction rule version |
| `created_at` | timestamptz | No | Creation time |

---

## 17.3 Evidence Type Values

Possible initial values:

```text
http_headers
http_status
redirect_chain
tls_certificate
cookie_attributes
response_excerpt
detector_observation
```

---

## 17.4 Prohibited Evidence

Evidence must not contain:

- Access tokens.
- Refresh tokens.
- Authorization headers.
- Full cookie values.
- Passwords.
- Private keys.
- API keys.
- Complete personal records.
- Full unbounded response bodies.
- Internal application secrets.

---

## 17.5 Constraints

- `content_hash` must be present.
- Payload must pass the redaction service.
- Payload size must be limited.
- Duplicate identical evidence for one finding should be rejected.

Suggested constraint:

```text
UNIQUE(finding_id, content_hash)
```

---

## 17.6 Deletion Behavior

```text
Finding deletion → CASCADE
```

---

# 18. Report Table

## 18.1 Table Name

```text
reports
```

Suggested Django model:

```text
reports.Report
```

---

## 18.2 Fields

| Field | Type | Null | Notes |
|---|---|---:|---|
| `id` | UUID | No | Primary key |
| `scan_id` | UUID | No | Foreign key to `scans` |
| `owner_id` | UUID | No | Foreign key to `users` |
| `version` | integer | No | Report version |
| `status` | varchar(20) | No | Generation state |
| `storage_key` | varchar(500) | Yes | Private storage reference |
| `mime_type` | varchar(100) | No | Normally `application/pdf` |
| `file_size_bytes` | bigint | Yes | Final file size |
| `checksum_sha256` | char(64) | Yes | File integrity digest |
| `generator_version` | varchar(30) | No | Report generator version |
| `generated_at` | timestamptz | Yes | Successful completion |
| `expires_at` | timestamptz | Yes | Optional report expiration |
| `download_count` | integer | No | Defaults to zero |
| `last_downloaded_at` | timestamptz | Yes | Latest authorized download |
| `error_code` | varchar(100) | Yes | Safe failure category |
| `error_message` | varchar(1000) | Yes | Safe display message |
| `created_at` | timestamptz | No | Creation time |
| `updated_at` | timestamptz | No | Last update |

---

## 18.3 Report Status Values

```text
queued
generating
completed
failed
expired
deleted
```

---

## 18.4 Constraints

- `version` must be greater than zero.
- A report version must be unique per scan.
- Completed reports require:
  - `storage_key`
  - `file_size_bytes`
  - `checksum_sha256`
  - `generated_at`
- Failed reports require a safe error code.
- `download_count` must be zero or greater.
- Report owner must match the scan owner.
- Storage keys must never be exposed directly to unauthorized users.

Suggested constraint:

```text
UNIQUE(scan_id, version)
```

---

## 18.5 Indexes

```text
scan_id
owner_id
status
created_at
expires_at
(owner_id, status)
```

---

## 18.6 Deletion Behavior

Deleting a report record requires deletion of the corresponding private storage object.

Report deletion must be auditable.

Scan purge may cascade to report metadata only after storage deletion succeeds or is safely queued.

---

# 19. Audit Log Table

## 19.1 Table Name

```text
audit_logs
```

Suggested Django model:

```text
audit.AuditLog
```

---

## 19.2 Fields

| Field | Type | Null | Notes |
|---|---|---:|---|
| `id` | UUID | No | Primary key |
| `actor_id` | UUID | Yes | Foreign key to `users` |
| `actor_type` | varchar(20) | No | Actor category |
| `action` | varchar(150) | No | Stable action key |
| `resource_type` | varchar(100) | Yes | Resource category |
| `resource_id` | UUID | Yes | Resource identifier snapshot |
| `outcome` | varchar(20) | No | Action result |
| `request_id` | UUID | Yes | API request correlation |
| `task_id` | UUID | Yes | Worker task correlation |
| `scan_id` | UUID | Yes | Optional scan relationship |
| `ip_address` | inet | Yes | Safe source address |
| `user_agent` | varchar(500) | Yes | Length-limited client metadata |
| `metadata` | jsonb | No | Redacted safe metadata |
| `created_at` | timestamptz | No | Event timestamp |

---

## 19.3 Actor Type Values

```text
anonymous
user
admin
worker
system
```

---

## 19.4 Outcome Values

```text
success
failure
denied
cancelled
```

---

## 19.5 Example Action Values

```text
account.registered
account.login_succeeded
account.login_failed
account.password_changed
account.suspended

target.created
target.updated
target.disabled
target.deleted

verification.created
verification.succeeded
verification.failed
verification.revoked

scope.created
scope.updated
scope.archived

scan.created
scan.started
scan.cancel_requested
scan.cancelled
scan.completed
scan.failed

report.requested
report.generated
report.downloaded
report.deleted

admin.role_changed
admin.platform_scanning_disabled
```

---

## 19.6 Constraints

- Audit records are append-only at the application level.
- Normal users cannot update or delete audit records.
- Metadata must be sanitized.
- Secrets are prohibited.
- A deleted user may result in `actor_id = NULL`, but actor type and safe historical context remain.
- `action` must use an approved stable identifier.

---

## 19.7 Indexes

```text
actor_id
actor_type
action
resource_type
resource_id
outcome
request_id
task_id
scan_id
created_at
(actor_id, created_at DESC)
(action, created_at DESC)
(resource_type, resource_id)
```

---

## 19.8 Deletion Behavior

Suggested actor foreign-key behavior:

```text
User hard deletion → SET NULL
```

Audit records should normally remain until their configured retention period expires.

Resource identifiers may remain as historical UUID values even after resource deletion.

---

# 20. Foreign-Key Summary

| Parent | Child | Recommended Behavior |
|---|---|---|
| User | AccountToken | `CASCADE` |
| User | AuthSession | `CASCADE` |
| User | Target | `PROTECT` during normal operation |
| User | Scan | `PROTECT` or anonymization workflow |
| User | Report | `PROTECT` or anonymization workflow |
| User | AuditLog | `SET NULL` |
| Target | TargetVerification | `CASCADE` only on approved hard deletion |
| Target | ScanScope | `PROTECT` while scans remain |
| Target | Scan | `PROTECT` |
| ScanScope | Scan | `PROTECT` |
| ScanProfile | Scan | `PROTECT` |
| Detector | ScanProfileDetector | `PROTECT` or retire |
| ScanProfile | ScanProfileDetector | `CASCADE` before profile use |
| Scan | ScanEvent | `CASCADE` during retention purge |
| Scan | Finding | `CASCADE` during retention purge |
| Finding | FindingEvidence | `CASCADE` |
| Scan | Report | Controlled cascade during purge |

---

# 21. Soft Deletion Strategy

The following resources should normally use soft deletion or state changes:

- User.
- Target.
- Scan profile.
- Detector.
- Report.

Reasons include:

- Historical scan integrity.
- Audit requirements.
- Incident investigation.
- Report ownership.
- Retention obligations.
- Prevention of accidental destructive deletion.

Soft-deleted resources must be excluded from normal user querysets.

---

# 22. User Account Deletion

Account deletion should use a staged workflow.

Recommended process:

1. Set account status to `deletion_pending`.
2. Revoke all authentication sessions.
3. Block new scans and reports.
4. Cancel eligible queued scans.
5. Apply retention rules.
6. Delete or anonymize personal profile fields.
7. Retain required security and audit records.
8. Set `anonymized_at`.
9. Set status to `anonymized`.

Potential anonymized values:

```text
username → deleted-user-<random-id>
email → deleted-<random-id>@invalid.local
```

The random identifier must not expose the original user identity.

---

# 23. Retention Support

Exact retention periods remain a policy decision.

The schema must support configurable retention for:

- Account tokens.
- Authentication sessions.
- Verification attempts.
- Scan events.
- Findings.
- Finding evidence.
- Reports.
- Audit logs.

Records requiring expiration should contain:

```text
expires_at
```

or have an expiration derived from:

```text
created_at + configured retention period
```

Retention cleanup must:

- Run as a controlled maintenance task.
- Be idempotent.
- Record failures.
- Delete private report objects safely.
- Avoid partial database corruption.
- Produce an audit or maintenance record.

---

# 24. Data Classification

## 24.1 Public or Low Sensitivity

Examples:

- Public profile names.
- Detector names.
- Scan profile names.
- General remediation guidance.

---

## 24.2 Personal Data

Examples:

- Email address.
- Username.
- IP address.
- User agent.
- Authentication activity.

---

## 24.3 Security-Sensitive Data

Examples:

- Target URLs.
- Verification records.
- Scope configuration.
- Scan findings.
- Finding evidence.
- Reports.
- Audit activity.
- Internal failure diagnostics.

---

## 24.4 Secret Data

Examples:

- Raw authentication tokens.
- Raw verification tokens.
- Passwords.
- API keys.
- Database credentials.
- Storage credentials.
- Private keys.

Secret data must not be stored in the domain tables defined by this document.

Approved secrets belong only in secure environment or secret-management systems.

---

# 25. Database Transactions

Transactions are required for critical workflows.

## 25.1 Scan Creation

One transaction should:

1. Validate current account and target state.
2. Create the scan.
3. Store immutable snapshots.
4. Create the audit event.
5. Commit before task submission.

If task submission fails after commit:

- The scan must not be reported as successfully queued.
- Its status must be updated safely.
- A retry or failure state must be recorded.

---

## 25.2 Scan Claiming

One transaction should:

1. Lock the scan row.
2. Validate its current status.
3. Validate task identity.
4. Recheck cancellation.
5. Change status to `validating` or `running`.
6. Record worker heartbeat.

Suggested Django mechanism:

```python
select_for_update()
```

---

## 25.3 Scan Finalization

One transaction should:

1. Confirm the worker owns the task.
2. Store final counts.
3. Store terminal status.
4. Store completion time.
5. Store safe final error information.
6. Create final audit event.

---

## 25.4 Verification Completion

One transaction should:

1. Lock the verification record.
2. Confirm token validity and attempt limits.
3. Store verification result.
4. Update target status and expiration.
5. Create audit event.

---

## 25.5 Report Completion

One transaction should:

1. Confirm private file upload succeeded.
2. Store storage key.
3. Store checksum and size.
4. Set report status to completed.
5. Create audit event.

---

# 26. Concurrency and Idempotency

## 26.1 Optimistic Concurrency

Important mutable records may use:

```text
lock_version
```

The value increments with protected updates.

---

## 26.2 Database Row Locks

Use row-level locks for:

- Scan task claiming.
- Scan cancellation.
- Verification completion.
- Report version creation.
- Active scope replacement.

---

## 26.3 Duplicate Task Protection

The system must prevent duplicate worker execution from creating:

- Duplicate findings.
- Duplicate reports.
- Duplicate finalization.
- Invalid status transitions.

Controls include:

- Unique `task_id`.
- Scan execution locks.
- Finding fingerprints.
- Unique report versions.
- Terminal-state checks.
- Idempotent service functions.

---

# 27. Database Security Requirements

The production database must:

- Use TLS where supported.
- Use a dedicated application credential.
- Avoid public unrestricted access.
- Use least privilege.
- Use separate credentials per environment.
- Maintain backups.
- Restrict administrative credentials.
- Log administrative access where supported.
- Use encrypted storage where supported.

The web application must not use database-owner credentials.

---

# 28. Environment Separation

The following environments must use separate databases:

```text
local
test
staging
production
```

Production data must not be copied to development without approved sanitization.

Automated tests must not connect to production or staging databases.

---

# 29. Migration Rules

Database migrations must:

- Be reviewed before production execution.
- Be committed to source control.
- Be repeatable.
- Include safe defaults where required.
- Avoid unbounded blocking operations where possible.
- Preserve backward compatibility during staged deployments where necessary.
- Include rollback or recovery notes for high-risk changes.

Data migrations must:

- Be idempotent where practical.
- Process large datasets in controlled batches.
- Avoid exposing sensitive values in logs.
- Include verification queries.

---

# 30. Initial Index Review

The following query patterns must remain efficient:

- Retrieve a user's targets.
- Retrieve a user's recent scans.
- Retrieve running scans.
- Retrieve scans for one target.
- Retrieve findings for one scan.
- Filter findings by severity.
- Retrieve report versions for one scan.
- Retrieve expiring verification records.
- Retrieve stale running scans.
- Review audit logs by actor, action, resource, and date.

Actual query plans will be reviewed using:

```text
EXPLAIN
EXPLAIN ANALYZE
```

against safe development or staging data.

---

# 31. Database Testing Requirements

Tests must verify:

- Case-insensitive email uniqueness.
- Case-insensitive username uniqueness.
- Canonical status constraints.
- Target ownership isolation.
- One active scope per target.
- Profile and detector version uniqueness.
- Scan terminal-state protection.
- Scan snapshot immutability.
- Finding deduplication.
- Report version uniqueness.
- Audit append-only behavior.
- Foreign-key deletion behavior.
- Token expiration and single-use behavior.
- Session revocation.
- Transaction rollback.
- Duplicate Celery task behavior.
- Account anonymization.
- Retention cleanup idempotency.

---

# 32. Seed Data

Development and test environments may include safe seed data for:

- Passive detector definitions.
- Passive scan profiles.
- Test users.
- Controlled local targets.
- Test findings.

Production seed data must include only approved system configuration.

Production must not include:

- Default administrator passwords.
- Demonstration credentials.
- Publicly known secrets.
- Unverified active detectors.
- Test reports.
- Arbitrary internet targets.

---

# 33. Accepted Database Decisions

1. PostgreSQL is the authoritative relational database.
2. UUIDs are used for public domain identifiers.
3. A custom Django user model is required from the first migration.
4. Email and username uniqueness are case-insensitive.
5. Redis is not permanent application storage.
6. Targets use soft deletion during normal operation.
7. Scans preserve immutable configuration snapshots.
8. Scope and profile configuration are versioned.
9. Scanner findings use severity, confidence, and validation status.
10. Findings use fingerprints for per-scan deduplication.
11. Report files remain outside PostgreSQL.
12. PostgreSQL stores private report metadata and references.
13. Raw authentication and verification tokens are never stored.
14. Audit logs are append-only at the application level.
15. User deletion uses a staged anonymization workflow.
16. Historical scans are protected from accidental parent deletion.
17. Foreign-key behavior must preserve audit and scan integrity.
18. Critical workflows use database transactions.
19. Worker operations must be idempotent.
20. Active detectors cannot be enabled without safety approval.
21. Codex, ChatGPT, Claude, and other AI development agents are not runtime database dependencies.
22. No database field will store AI-agent credentials unless a future approved product feature explicitly requires them.

---

# 34. Pending Database Decisions

The following decisions remain open:

1. Exact authentication package.
2. Exact authentication session implementation.
3. Exact retention periods.
4. Exact account anonymization delay.
5. Exact report expiration period.
6. Exact audit retention period.
7. Whether report download events require a separate table.
8. Whether scan events require database partitioning later.
9. Whether audit logs require database partitioning later.
10. Exact production backup provider.
11. Exact backup retention policy.
12. Exact disaster-recovery targets.
13. Whether some JSON structures require separate relational tables later.
14. Exact maximum field sizes after implementation testing.
15. Exact production scan limits.
16. Whether database-level row-level security will be added as defense in depth.

---

# 35. Acceptance Criteria

This database schema is accepted when:

- All main entities are defined.
- Ownership relationships are defined.
- Primary keys are defined.
- Foreign-key behavior is defined.
- Canonical state values are defined.
- Important constraints are defined.
- Important indexes are defined.
- Scan snapshots are defined.
- Deletion behavior is defined.
- Retention support is defined.
- Security-sensitive data is classified.
- Transactions are defined.
- Concurrency controls are defined.
- Migration rules are defined.
- Database tests are identified.
- Accepted and pending decisions are recorded.

---

# 36. Next Document

The next planning document will be:

```text
docs/API_SPEC.md
```

It will define:

- API conventions.
- Authentication endpoints.
- User endpoints.
- Target endpoints.
- Verification endpoints.
- Scope endpoints.
- Scan profile endpoints.
- Scan endpoints.
- Scan event endpoints.
- Finding endpoints.
- Report endpoints.
- Administrative endpoints.
- Request schemas.
- Response schemas.
- Error schemas.
- Pagination.
- Filtering.
- Rate limits.
- Authorization requirements.
