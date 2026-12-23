# Legal matter folder structure and ontology

This is a structure-only template. Keep populated matter cards, identities, case numbers, procedural status, privileged files,
and source links in the designated restricted workspace. See [work product and confirmations](WORK_PRODUCT_AND_CONFIRMATIONS.md)
for storage and access precedence.

## 1. Status vocabulary

Assign one verified status to each matter, claim, or track. Use `FILED-ACTIVE`, `POST-JUDGMENT`, `ON-APPEAL`, `CLOSED`,
`POTENTIAL-NOT-FILED`, or `PARKED`. Record the supporting source and as-of date in the restricted card.

## 2. Matter register

Use a private register with one record per matter. Store the identifier, forum, status, parties and roles, deadlines, responsible
reviewer, and access-controlled source references. Public examples should use synthetic data or empty fields.

## 3. Folder template (identical in every matter)
```
LEGAL MATTERS/
  <KEY> <Matter name>/
    00_Matter_Card          one doc: parties (IDs), forum, cause no., status, deadlines, counsel, links
    01_Pleadings_Orders     court filings and orders (served or filed copies only)
    02_Evidence_Raw         originals, never edited; sha256 recorded in the evidence index
    03_Evidence_Derivatives OCR text, extracts, redacted copies (each points to its raw file)
    04_Timelines            master timeline + views by claim and by party
    05_Claims_Defenses      claim register: elements → facts → evidence
    06_Discovery_Production requests, responses, production sets, privilege logs
    07_Damages              model inputs, calculations, reasoning (audience outputs 4 and 7)
    08_Drafts_For_Counsel   work product: drafts only, attorney review required
    09_Correspondence       letters and emails with counsel, courts, opposing parties
    10_Deposition_Prep      prior-statement index, topics, exhibits (audience output 6)
```
## 4. Ontology (node and edge types)
- **Nodes:** Matter, Party (person / entity, with ID), Claim, Element, Fact, Evidence, TimelineEvent, Deadline,
  Production (Bates range), Contract, Account, DamageItem, PredicateAct (PARKED).
- **Edges:**
  - Matter–has→Claim–requires→Element–proven_by→Fact–supported_by→Evidence
  - TimelineEvent–cites→Evidence
  - Party–party_to→Matter
  - Contract–binds→Party
  - DamageItem–derived_from→Fact
  - Evidence–produced_as→Production
- **Claim typing on every statement:**
  - `FACT`: needs the fact check
  - `INFERENCE`: fact check + logic
  - `OPINION`: ethics review
  - `LEGAL_CONCLUSION`: citation + logic + ethics, and an attorney decides
- **Example confidence scale**:
  - 1.00: signed primary document
  - 0.95: authenticated original
  - 0.90 / 0.85: investor or internal use
  - below 0.80: internal only, flagged
- **Evidence labels:** VERIFIED · STATEMENT · OWNER-STATED · DISPUTED · AI-GENERATED (non-source).
- **Production scope:** RESPONSIVE · OUT-OF-SCOPE (with a written reason) · ATTORNEY-REVIEW → privilege log.

## 5. Record cards

Use the [matter card template](templates/matter.md), the [document card](templates/document.md), and other record templates as
appropriate. Keep completed cards alongside evidence in the restricted matter workspace. Preserve source versions and identifiers
in the authorized register.
