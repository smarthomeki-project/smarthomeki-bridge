# V3 acceptance checklist

Development only; not a release.

Implemented: dashboard batch editing, backup restore, audit, family calendar batch creation, automation draft validation, administrator checks.

Not implemented: automation persistence, helper management, integration management, deferred execution wiring, calendar update/delete.

Before installation:
- Confirm CI success and review changes against main.
- Back up installed integration and HA configuration; retain V2.1.1 rollback package.
- Verify manifest and MCP server version consistency before release.
- Verify approval helper is not exposed to agent-controlled services; admin context alone does not prove a human pressed it.
- Test approval expiry, concurrent proposals, unauthorized requests, dashboard backup and restore, and calendar partial failure in a test instance.
- Verify existing energy, calendar and device functions remain compatible.
- Obtain explicit installation approval. Restart once and reconnect MCP if needed.
- Verify tools and read-only calls before proposing a harmless reversible dashboard change.
- On failure restore previous integration and configuration from backup; restart and verify. Never automatically retry uncertain calendar writes.

Do not claim production readiness from isolated unit tests alone.
