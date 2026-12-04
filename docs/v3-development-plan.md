# SmartHomeKI Bridge v3 — development plan

Status: planning; no runtime changes. Stable main remains 2.1.1.

## Scope
- Bounded entity, registry, integration, service capability and recorder discovery; historical energy, heating, water and environmental metrics, tariff history and explicit missing-data handling.
- Dashboard/view/card management, responsive layouts, resources and themes.
- Automations, scripts, scenes, helpers, templates, notifications and utility meters through validated supported interfaces.
- Calendar CRUD where supported, recurrence, to-do lists and schedules.
- Core diagnostics, repair issues, system metrics, supervisor/add-on logs and update inventory where supported by installation and permissions.
- Integration configuration flows and HACS/Marketplace lifecycle where supported; no arbitrary shell, filesystem, secrets or unrestricted service calls.

## Security architecture
Read-only capabilities are bounded and locally scoped. Redact secrets and personal data before returning diagnostics; do not expose raw logs by default. Keep household-specific configuration local. Public commits must contain only generic examples and synthetic test data. Review contributor metadata before public publication.

Writes require explicit user approval plus the existing physical HA approval mechanism. Batch proposals bind an immutable operation list, target identifiers, preconditions, expiry and digest. Reject concurrent/stale proposals; consume approval once. Validate again immediately before execution. Snapshot affected reversible state, verify each operation, stop on failure, report partial completion and offer controlled rollback. Do not promise atomicity across external services. Separate approval for updates, restarts, destructive actions and critical devices. No privilege escalation or unrestricted terminal.

## Delivery stages
1. Audit existing modules and HA API compatibility; inventory supported/unsupported capabilities.
2. Implement bounded read-only diagnostics and capability discovery, with redaction tests.
3. Implement proposal lifecycle and reversible dashboard changes with concurrency tests.
4. Add validated automation/helper/template operations and calendar extensions incrementally.
5. Evaluate supervisor, integration and marketplace interfaces; fail closed if unavailable.
6. Test against a separate HA instance; verify backup and recovery; review privacy and permissions.
7. Release only after explicit approval and successful validation. Preserve local entity mappings and recorder history.

## Checkpoint
Branch created from main; manifest and primary/extension modules inspected. Existing history limit 7 days, statistics limit 366 days, calendar creation and bounded device controls present. Weekly report currently excludes Sunday; correct reporting semantics and historical tariffs in later work. No implementation or deployment yet. Next: complete audit of proposal lifecycle, authentication and supported HA APIs.
