# Repository Instructions for AI Coding Agents

## Project

This repository contains the Authorized Web Security Scanner.

The product is a defensive security platform for websites and web applications that the user owns or is explicitly authorized to test.

The repository uses:

- React and TypeScript for the frontend.
- Django and Django REST Framework for the backend.
- PostgreSQL as the authoritative database.
- Redis and Celery for asynchronous processing.
- A centralized Safe Transport Gateway for all target-facing network requests.
- Private storage for generated reports.

The project is implemented as a modular monolith with asynchronous workers.

---

# 1. Mandatory Reading Order

Before modifying code, read:

1. `PROJECT_CHARTER.md`
2. `docs/REQUIREMENTS.md`
3. `docs/SECURITY_MODEL.md`
4. `docs/ARCHITECTURE.md`
5. `docs/DATABASE_SCHEMA.md`
6. `docs/API_SPEC.md`
7. `docs/TEST_STRATEGY.md`
8. `docs/EXTERNAL_SERVICES.md`
9. `docs/IMPLEMENTATION_PLAN.md`
10. This file

For a focused task, also inspect:

- Existing source files.
- Existing tests.
- Related migrations.
- Related configuration.
- Relevant Architecture Decision Records.

Do not rely only on the task prompt when the repository already contains applicable documentation.

---

# 2. Source of Truth

Approved project documents define expected behavior.

If code, task instructions, and documents conflict:

1. Stop.
2. Identify the conflict.
3. Explain the effect.
4. Propose the smallest safe resolution.
5. Update documentation or add an ADR when approved.
6. Do not silently select a different architecture.

Never rewrite approved behavior simply because another approach is easier to generate.

---

# 3. Working Method

Work in small, testable tasks.

For every task:

1. Inspect the repository.
2. Read relevant documentation.
3. Identify existing patterns.
4. State assumptions.
5. Make the minimum required changes.
6. Add or update tests.
7. Run required commands.
8. Review the diff.
9. Report exact results.
10. Identify remaining limitations.

Do not implement several independent phases in one task unless explicitly requested.

---

# 4. Non-Negotiable Security Boundary

The scanner may assess only targets that:

- Belong to the authenticated user.
- Are stored in the database.
- Meet current target-status requirements.
- Use an approved scope.
- Use an approved scan profile.
- Satisfy verification requirements.
- Satisfy platform and account limits.

Active scanning must remain disabled until all documented security gates pass.

Never implement or enable:

- Unrestricted third-party scanning.
- Internet-wide scanning.
- Password attacks.
- Credential stuffing.
- Denial-of-service testing.
- Destructive payloads.
- File deletion.
- Data modification.
- Malware upload.
- Persistence.
- Stealth or evasion.
- Security-control bypass.
- Unrestricted crawling.

---

# 5. Target-Facing Network Rule

All network requests to targets must pass through the centralized Safe Transport Gateway.

Scanner detectors and HTTP verification implementations must not directly create or use target-facing network clients.

Prohibited direct use inside detector and verification modules includes:

```text
requests
httpx
aiohttp
urllib.request
raw sockets
custom target-facing socket clients
```

The reviewed transport infrastructure may use one approved HTTP client internally.

The Safe Transport Gateway must enforce:

- Scheme restrictions.
- URL normalization.
- Hostname validation.
- DNS resolution.
- IPv4 validation.
- IPv6 validation.
- Private-address blocking.
- Loopback blocking.
- Link-local blocking.
- Reserved-address blocking.
- Metadata-destination blocking.
- Port allowlist.
- Scope restrictions.
- Manual redirect validation.
- Connection timeout.
- Read timeout.
- Total timeout.
- Response-size limit.
- Decompressed-size limit.
- Request budget.
- Cancellation.
- Safe error normalization.

Automatic redirect following must remain disabled.

---

# 6. Authorization Rules

Security checks must be enforced by the backend.

Frontend checks are for user experience only.

For every protected resource:

- Authenticate the user.
- Check account status.
- Check role when required.
- Filter by ownership.
- Validate object state.
- Validate the requested operation.

Normal users must not access another user's:

- Targets.
- Verification records.
- Scopes.
- Scans.
- Scan events.
- Findings.
- Finding evidence.
- Reports.

Tests must include cross-user negative cases.

UUIDs do not replace authorization.

---

# 7. Authentication Rules

Do not:

- Store plain-text passwords.
- Return password hashes.
- Store long-lived authentication credentials in browser local storage.
- Expose refresh credentials to frontend JavaScript.
- Return detailed account-enumeration errors.
- Allow registration payloads to set roles or administrative flags.
- Log access or refresh credentials.

Authentication behavior must follow:

```text
docs/API_SPEC.md
docs/SECURITY_MODEL.md
```

Cookie-authenticated operations require CSRF protection.

---

# 8. Secret Management

Never commit:

- API keys.
- Passwords.
- Private keys.
- Access tokens.
- Refresh tokens.
- Database credentials.
- Redis credentials.
- Storage credentials.
- Real `.env` files.
- Production certificates.

Use:

```text
.env.example
```

for variable names and safe placeholders only.

Real values belong in:

- Local ignored environment files.
- GitHub encrypted secrets.
- Hosting-provider environment variables.
- Approved secret-management systems.

If a secret is found:

1. Do not repeat it in output.
2. Stop using it.
3. Report its file and category without printing the value.
4. Recommend revocation and rotation.
5. Check whether it entered Git history.
6. Add prevention controls.

---

# 9. Database Rules

Use Django ORM or reviewed parameterized SQL.

Do not:

- Build SQL through string concatenation.
- Use database-owner credentials for the application.
- Delete historical security data casually.
- change immutable scan snapshots after execution begins.
- Store raw authentication or verification tokens.
- Store full unbounded target response bodies.

Use transactions for:

- Scan creation and its audit event.
- Scan claiming.
- Scan finalization.
- Verification completion.
- Scope activation.
- Report completion.
- Critical administrative state changes.

Respect foreign-key and retention rules in:

```text
docs/DATABASE_SCHEMA.md
```

---

# 10. Celery and Worker Rules

Celery task payloads should contain identifiers, not sensitive objects.

Preferred payload:

```json
{
  "scan_id": "uuid",
  "task_id": "uuid"
}
```

Workers must:

- Reload current database state.
- Validate task identity.
- Recheck account state.
- Recheck target state.
- Recheck platform controls.
- Recheck cancellation.
- Acquire the appropriate lock.
- Handle duplicate delivery safely.
- Enforce time limits.
- Enforce request budgets.
- Use bounded retries.
- Finalize transactionally.

Do not retry:

- Authorization failure.
- Scope violation.
- Blocked destination.
- Invalid target.
- User cancellation.
- Verification failure.
- Prohibited port.

---

# 11. Finding Rules

Every scanner result must use:

## Severity

```text
critical
high
medium
low
informational
```

## Confidence

```text
high
medium
low
```

## Validation Status

```text
confirmed
likely
potential
informational
passed
inconclusive
error
```

Do not claim a finding is confirmed without sufficient evidence.

Do not automatically classify:

- A `200` admin page as broken access control.
- `robots.txt` existence as a vulnerability.
- Reflected text as executed XSS.
- A missing header as critical.
- A server banner as exploitable.
- A timeout as a vulnerability.

Evidence must be sanitized before storage.

---

# 12. Logging Rules

Use structured logging.

Allowed safe fields may include:

- Request ID.
- Task ID.
- Scan ID.
- User ID.
- Target ID.
- Route name.
- Status code.
- Duration.
- Safe error code.

Never log:

- Passwords.
- Access tokens.
- Refresh tokens.
- Authorization headers.
- Full cookies.
- Verification tokens.
- API keys.
- Private keys.
- Database URLs.
- Redis URLs.
- Storage credentials.
- Full target response bodies.

Untrusted log values must be length limited and safely structured.

---

# 13. Report Rules

Reports must:

- Use private storage.
- Require authorization before download.
- Escape untrusted content.
- Avoid external resource loading.
- Omit secrets.
- Omit full cookies.
- Omit authorization headers.
- Omit private storage paths.
- Include a checksum.
- Include a report version.
- Include scanner limitations.
- Include authorization and scope information.

Temporary files must be removed safely.

---

# 14. Frontend Rules

Use:

- React.
- TypeScript.
- Vite.
- Tailwind CSS.
- React Router.
- TanStack Query.
- Accessible semantic HTML.

Organize frontend code by feature.

Do not:

- Store long-lived secrets in browser storage.
- Render raw untrusted HTML.
- Depend on frontend-only authorization.
- Expose backend secrets through `VITE_` variables.
- Use color as the only severity indicator.
- hide errors without feedback.
- create inaccessible icon-only controls without labels.

Every asynchronous screen must include:

- Loading state.
- Empty state.
- Success state.
- Validation error.
- Permission error.
- Network error.
- Server error.

---

# 15. Design Rules

Before substantial UI implementation:

- Read requirements and user flows.
- Review existing components and design tokens.
- Define a consistent system.
- Avoid filler content.
- Use only information the product actually needs.
- Maintain clear information hierarchy.
- Support responsive layouts.
- Use keyboard-accessible interactions.
- Use visible focus states.
- Use sufficient contrast.
- Keep security results readable.
- Avoid misleading claims.

Do not redesign unrelated screens during a focused change.

When making a small visual correction, change only the requested element unless a broader redesign is explicitly approved.

---

# 16. Dependency Rules

Do not add a dependency without explaining:

- What problem it solves.
- Why existing functionality is insufficient.
- Whether it is runtime or development only.
- Its official source.
- Its license.
- Its maintenance status.
- Security concerns.
- Important alternatives.
- How it will be tested.
- How it can be replaced.

Commit dependency lockfiles.

Do not copy code from an external repository without reviewing:

- License.
- Maintenance.
- Security.
- Network behavior.
- Filesystem behavior.
- Secret handling.
- Compatibility with the Safe Transport Gateway.

---

# 17. External Service Rules

Before adding a provider, update:

```text
docs/EXTERNAL_SERVICES.md
```

Document:

- Purpose.
- Classification.
- Approval status.
- Data shared.
- Credentials required.
- Free-tier limits.
- Pricing risk.
- Rate limits.
- Security.
- Privacy.
- Failure behavior.
- Vendor lock-in.
- Replacement strategy.

Do not treat a free account as production approval.

The core product does not require an AI-provider API.

---

# 18. Test Requirements

Every feature task must include tests appropriate to its risk.

Required categories may include:

- Unit tests.
- Database tests.
- API tests.
- Authorization tests.
- Integration tests.
- Worker tests.
- Frontend tests.
- Accessibility tests.
- End-to-end tests.
- Security regression tests.

Security defects require regression tests.

Scanner tests must use:

- Mocked transports.
- Controlled local fixtures.
- Approved intentionally vulnerable local applications where necessary.

Do not run automated scanner tests against arbitrary public systems.

---

# 19. Required Verification

When configured, run the applicable commands.

Backend:

```bash
ruff format --check .
ruff check .
mypy .
python manage.py check
pytest
```

Before production:

```bash
python manage.py check --deploy
```

Frontend:

```bash
npm run format:check
npm run lint
npm run typecheck
npm run test
npm run build
```

End to end:

```bash
npm run test:e2e
```

Repository verification:

```bash
make verify
```

If a command does not yet exist:

- Do not invent output.
- State that it is not configured.
- Run the nearest available verified command.
- Recommend the missing command as follow-up work.

---

# 20. Test Result Honesty

Never write:

```text
All tests pass.
```

unless the tests were actually executed successfully.

The final task report must distinguish:

- Executed and passed.
- Executed and failed.
- Not executed.
- Not configured.
- Skipped with reason.

Do not infer test success from reading code.

---

# 21. Change-Scope Rules

Before editing, identify:

- Files allowed to change.
- Files that should remain untouched.
- Required migration impact.
- Required API impact.
- Required documentation impact.

Avoid:

- Unrelated refactoring.
- Broad formatting changes.
- Renaming unrelated files.
- Updating dependencies unrelated to the task.
- Rewriting documentation without reason.
- Combining feature work with cleanup.

---

# 22. Git Rules

Before completing a task:

1. Review `git status`.
2. Review the diff.
3. Confirm no secret is present.
4. Confirm generated files are expected.
5. Confirm lockfiles are intentional.
6. Confirm migrations match model changes.
7. Confirm tests were added.
8. Confirm documentation is current.

Do not commit:

- `.env`.
- Private keys.
- Build output.
- Local database files.
- Test reports unless intentionally configured.
- Generated private reports.
- IDE-specific local files.

---

# 23. Migration Rules

For model changes:

- Create migrations.
- Review migration output.
- Test against a clean database.
- Test from the previous supported schema when applicable.
- Avoid unsafe irreversible data loss.
- Add recovery notes for high-risk migrations.
- Do not edit old applied migrations casually.

A migration must be included with its corresponding model change.

---

# 24. API Rules

Follow:

```text
docs/API_SPEC.md
```

Maintain:

- `/api/v1/` versioning.
- Standard response envelope.
- Standard error envelope.
- Stable machine-readable error codes.
- UUID resource identifiers.
- Pagination.
- Approved filtering.
- Approved ordering.
- Idempotency for sensitive create operations.
- Ownership filtering.
- Safe error redaction.

Do not add arbitrary-URL scan creation.

---

# 25. Documentation Rules

Update documentation when behavior changes.

Use an ADR for significant technical decisions.

Do not claim a planned feature is implemented.

Mark unfinished functionality clearly as:

```text
planned
not implemented
disabled
experimental
```

Maintain consistency across:

- Requirements.
- Architecture.
- Database schema.
- API specification.
- Test strategy.
- External services.
- README.
- Environment example.

---

# 26. AI Agent Boundary

Codex, ChatGPT, Claude, and other coding agents are development tools only.

They are not production runtime dependencies.

Do not:

- Add an AI API merely because an agent can use one.
- Send production data to an AI provider.
- Send reports or findings to an AI provider without an approved feature and privacy review.
- Commit AI-provider credentials.
- treat AI-generated code as verified automatically.
- treat AI output as test evidence.

All AI-generated changes require diff review and executed tests.

---

# 27. Final Response Format

At the end of a coding task, report:

## Summary

Describe the implemented outcome.

## Files Changed

List created, modified, and deleted files.

## Dependencies

List added, removed, or updated dependencies and why.

## Commands Executed

List exact commands.

## Test Results

State exact results.

## Security Review

State relevant controls and risks.

## Known Limitations

State unfinished or uncertain items.

## Suggested Next Task

Recommend one focused next step.

Do not provide a vague success statement.

---

# 28. Stop Conditions

Stop and report before proceeding when:

- A real secret is discovered.
- Requirements conflict.
- A migration may destroy data.
- An external dependency has no clear license.
- A task would enable unauthorized scanning.
- A detector would bypass the Safe Transport Gateway.
- Active scanning is requested before gates pass.
- Required files are unavailable.
- Required test infrastructure cannot be run.
- The requested change would expose another user's data.
- The task requires unapproved destructive behavior.

---

# 29. Definition of Done

A task is complete only when:

- Scope is satisfied.
- Security requirements are satisfied.
- Tests are added.
- Required tests pass.
- Errors are handled.
- Documentation is updated.
- No secret is present.
- Diff is reviewed.
- Known limitations are stated.
- The result is ready for a focused commit.
