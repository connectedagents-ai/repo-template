# Microsoft tenant migration

Maintain the source and destination tenant inventory, account addresses, and migration approvals in the restricted operations workspace.

1. Identify the authorized source and destination, mailbox and file scopes, and records subject to legal hold. Verify independent access to the destination.
2. Produce a read-only file and mail inventory. Review the complete migration plan and exclusions with the owner, including retention and rollback.
3. Migrate an approved pilot. Verify mailbox content and permissions, then compare file counts and checksums. Keep source records intact.
4. Copy approved batches, record failures, and reconcile the destination against the manifest. Use the approved restricted evidence store for privileged or held material.
5. Complete the retention period and review access, rollback, and dependencies with the owner before retiring a source.
6. Use the [duplicate reports](../dedup/README.md) to identify candidate duplicates. Store report and cleanup decisions in restricted operations.
