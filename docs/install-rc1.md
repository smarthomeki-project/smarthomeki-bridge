# RC1 installation and rollback

Candidate source: commit 511b387913d3a4c98cdca15323f2a9deb7a4db2d. Previous source: a301991b803c7f8a692853d59ccf73c8808690bc.

Do not install until explicitly approved. Create a full HA backup and download it securely. Preserve the actual installed custom_components/smarthomeki_bridge directory separately; repository source is not a substitute for the installed copy. Preserve local YAML and storage configuration; never publish them.

Extract the candidate archive locally. Replace only the integration directory with the candidate integration directory, retaining local configuration. Check HA configuration, then restart once. Verify startup logs, authenticated MCP discovery, existing read tools, and that the approval helper is not exposed to agent-controlled services. Test an explicitly approved reversible dashboard change and restore. Check expiry and rejection. Do not test calendar writes against the family calendar without explicit approval.

If startup, authorization or verification fails, stop writes, restore the actual previous integration directory and restart. Restore dashboard/configuration backup separately if changed. Never blindly retry uncertain calendar writes. RC1 is not production validated. Automation persistence, helper and integration management remain unavailable.
