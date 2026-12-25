# Work product and confirmations

Privileged and potentially privileged work product belongs in the **designated restricted matter workspace** under `LEGAL MATTERS/<matter>/`. This includes drafts for counsel, legal analysis, strategy, and logs or receipts that reveal their contents. Use the appropriate matter subfolder and access controls from the [matter ontology](LEGAL_MATTERS_ONTOLOGY.md). A case-file tool may stage or process the material on the approved encrypted local volume. Transfer it to the designated workspace only when authorized.

Restricted storage takes precedence over general intake and project-registry rules. Keep matter facts, identifiers, document links, and privileged work product out of shared intake, general-purpose AI memory, public Git repositories, issues, and PRs. A shared handoff may contain a sanitized status after review. If the authorized destination is unavailable, stop persistence and surface the access issue to the owner.

## Segments

| Code | Segment | Storage |
| --- | --- | --- |
| WP-PRIV | Privileged or potentially privileged work product | Restricted matter workspace, in the appropriate subfolder |
| WP-OPS | Nonprivileged operational work product | Approved project destination with access appropriate to the underlying data |
| PROD | Production and filing materials | Access-controlled production folder for the matter, with the version served or filed preserved |
| CNF | Approvals, sends, confirmations, and receipts | Register and evidence file in the workspace authorized for the event |
| RCPT | Agent run receipts | Restricted matter ledger when matter-linked. Otherwise use the authorized project ledger. |

Mark potentially privileged material `privilege_status: pending_review`. Counsel determines privilege.

## Record fields

Record the ledger ID, timestamp in UTC, segment, action, status, authorized location, and responsible person or agent. Record exact approval wording and scope for approvals, the version and delivery receipt for sends, and source references where the ledger audience has access. Keep matter IDs, document links, and fact-bearing receipt descriptions within the restricted matter ledger.
