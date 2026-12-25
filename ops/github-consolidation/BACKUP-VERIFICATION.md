# Verify a repository backup

Use this checklist to verify recovery points before repository migration, archive, or cleanup. Keep organization-specific inventory and backup commands in restricted operations.

- Start with an explicit, reviewed allowlist. Exclude sensitive and unclassified repositories by default, including repositories with secrets, privileged material, or customer data in their history. Keep any exception and its approved destination in restricted operations.
- Verify the backup target is the intended mounted and encrypted volume before writing. Record its identity, available capacity, and the backup timestamp.
- Preserve a dated recovery point before refreshing a mirror. Verify expected branches and tags against the inventory, run Git object integrity checks, and fetch and verify Git LFS objects where used.
- Restore a representative repository from the backup into a separate test location. Verify a checkout of a recorded ref and recover an LFS-managed file where applicable. Record any GitHub metadata or release assets that require a separate export.
- Reconcile every allowlisted repository as verified or failed. Record exclusions and failures explicitly. Treat a failed or unverified recovery point as incomplete for that repository.
