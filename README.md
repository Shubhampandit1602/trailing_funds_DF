# FundTrace | Financial Transaction Forensics & Fund-Tracing Research

**Status:** R&D prototype — evidence modelling and integrity-validation foundation implemented. Bank-specific parsers, normalisation exports and fund-trail matching are under development.

FundTrace is an individual research and development project addressing the preparation and analysis of heterogeneous bank statements in financial-fraud investigations. It is designed to support authorised investigators in building traceable transaction datasets and, in subsequent stages, identifying potential relationships between accounts and movements of funds.

This repository presents selected source code, forensic methodology and reproducible validation tests. The broader research implementation is maintained separately; this public edition is not a complete fund-tracing application.

## 1. Investigative problem

Cyber-enabled financial fraud may involve multiple bank accounts, inconsistent statement layouts, intermediary accounts and subsequent transfers or withdrawals. Before examining potential fund trails, investigators must reconcile differences in transaction dates, debit/credit representation, reference numbers, narrations and balances.

Manual consolidation can introduce omissions, transcription errors and loss of source context. FundTrace addresses this preparation stage with structured data modelling and integrity checks, while reserving conclusions about transaction relationships for investigator review.

## 2. Intended investigative applications

| Application | Intended capability |
| --- | --- |
| Cybercrime and economic-offence investigations | Consolidate statements from multiple accounts for structured examination. |
| Digital forensic laboratories | Retain source-row lineage and document transformations for review. |
| Financial fraud and mule-account investigations | Identify candidate transfers and intermediary accounts with stated supporting signals. |
| Layering and cash-out analysis | Examine sequences of transfers and withdrawals without assuming criminal intent. |
| Investigator review | Present candidate relationships, uncertainty and source references for human assessment. |

These are research objectives, not claims of deployment, adoption, official endorsement or operational validation by any government organisation.

## 3. Current implementation and architecture

```mermaid
flowchart TD
    A[Synthetic bank statements] --> B[Layout-specific parsing - planned]
    B --> C[Common transaction schema - implemented]
    C --> D[Integrity checks - implemented]
    D --> E[Normalised export - planned]
    E --> F[Transfer and entity matching - planned]
    F --> G[Investigator review - planned]
    H[Synthetic generator - implemented in research core] --> A
```

The public edition includes a common schema, integrity checks and a parser interface. The diagram describes the intended pipeline; its stages are not yet integrated end to end.

| Component | Status | Public edition |
| --- | --- | --- |
| Transaction, skipped-row and change-log models | Implemented | Included |
| SHA-256 hashing and integrity checks | Implemented | Included |
| Parser interface and registry | Implemented | Included |
| Synthetic statement generator and ground truth | Implemented | Not included |
| Three bank-layout parsers and normalised export | Planned | Not included |
| Explainable transfer and entity matching | Planned | Not included |
| Investigator review and decision logging | Planned | Not included |
| Case-driven views and assisted column mapping | Planned | Not included |

## 4. Forensic methodology

The design prioritises evidence preservation, traceability and reproducibility:

| Control | Implementation or design intent |
| --- | --- |
| Source integrity | SHA-256 comparison against a recorded file hash; the source path must be passed to `verify()` to enable this check. |
| Row accounting | Detect missing, duplicate and out-of-range row numbers relative to the supplied source-row count. Non-transaction rows have a recorded skip reason. |
| Source lineage | Retain source filename, sheet, physical row number and a position-based transaction identifier. |
| Original field context | Schema provides `raw_row` and `extras` for original parsed values and unmapped fields. Original files must remain preserved. |
| Monetary representation | Python `Decimal` for financial fields; basic checks reject negative debit/credit values and simultaneous positive debit and credit. |
| Balance continuity | Compare successive available balances in source-row order using `previous balance + credit - debit`. |
| Transformation records | Change-log schema records original value, normalised value and rule; the current validator checks that each log refers to a known transaction. |

These controls support integrity assessment but do not independently prove statement authenticity, completeness of extraction, or a legally sufficient chain of custody. A failed check is a reason for review, not evidence of deliberate tampering by itself.

## 5. Synthetic financial-fraud case study

The research dataset uses fictional bank layouts and invented account holders. It contains a controlled scenario involving transfers through intermediary accounts, withdrawals, similar names and legitimate decoy transfers.

| Dataset characteristic | Seed-42 snapshot |
| --- | ---: |
| Fictional statement layouts (CSV and XLSX) | 3 |
| Account statements | 10 |
| Source rows | 243 |
| Transaction records | 179 |
| Planted fraud-chain transfers | 8 |
| Legitimate decoy transfers | 2 |
| Planted cash-out records | 4 |

The numbers above describe the supplied synthetic dataset and its answer key, not the results of a completed normalisation or matching engine. The generator, full statements and ground truth are excluded from this public edition.

The controlled case includes missing shared references, delayed credits, identical transfer amounts and ambiguous name aliases. These are intended to evaluate future matching logic without using actual financial records.

## 6. Public technical demonstration

### Repository structure

```text
src/fundtrace/
  __init__.py
  schema.py
  integrity.py
  parsers/
    __init__.py
    base.py
tests/
  test_integrity.py
docs/
  validation.md
pyproject.toml
README.md
```

### Reproduce the validation tests

Requires Python 3.10 or newer. Run from the repository root in a dedicated virtual environment.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pytest -q
```

On Linux/macOS, use `.venv/bin/python` in place of `.\.venv\Scripts\python.exe`.

The public test suite checks valid row accounting and detection of missing/duplicate/out-of-range rows, inconsistent balances, invalid money values, invalid change-log references, changed file hashes, stable position-based identifiers and parser registration. Test fixtures construct transaction records directly; they do not parse bank statements.

See [validation notes](docs/validation.md) for the tested environment, scope and limitations.

<!-- Add genuine screenshots after execution. Do not present synthetic ground truth as tool output or add screenshots for unimplemented modules. -->

## 7. Explainable investigation support (planned)

The matching stage will examine exact amounts, configurable date windows, available transaction references and name similarity. Candidate relationships will carry supporting reasons and uncertainty. Repeated amounts, missing references and near-identical names will be treated as potential ambiguities rather than definitive identities.

The investigator will retain responsibility for acceptance or rejection. A candidate link will not, on its own, establish money laundering, account ownership, criminal intent or a legally proven fund trail. AI-assisted column mapping, if developed, will be subject to human confirmation and will not modify source evidence.

## 8. Limitations and validation boundaries

- No bank-specific parser, completed cross-bank normalisation, transfer matching or investigator report is included in this edition.
- The current position-based transaction identifier may collide across files with identical names, sheets and row positions.
- Row accounting trusts the supplied source-row count; it does not independently verify source-to-output field accuracy or completeness of transformation logs.
- Balance continuity cannot establish opening-balance accuracy and is interrupted by unavailable balances.
- Matching accuracy, precision, recall, real-bank compatibility and large-volume performance have not been established.
- Validation is restricted to synthetic data and unit-test fixtures. Production use would require independent testing, evidence-management procedures, security controls and appropriate authorisation.

## 9. Development roadmap

1. Implement and validate three fictional bank-layout parsers against synthetic ground truth.
2. Export normalised transactions, skipped rows, transformation logs and file manifests.
3. Develop explainable transfer matching, entity-link candidates and ambiguity reporting.
4. Evaluate false positives, precision and recall on held-out synthetic scenarios.
5. Produce investigator-facing review outputs with source references and decision logging.
6. Evaluate case-driven views, assisted mapping and scalability.

## 10. Research ownership and responsible use

**Project:** Individual R&D prototype by Shubham Pandit, postgraduate student in Digital Forensics and Information Security, National Forensic Sciences University (NFSU).

This is an academic research project, not an official government or law-enforcement product. Public demonstrations are limited to synthetic data. No real banking records, confidential case material or personal financial information should be submitted to the project or published in this repository.

The public repository contains a selected technical subset. Additional implementation details or controlled demonstrations may be shared subject to applicable publication permissions. All findings must be independently reviewed by authorised personnel before any investigative or evidential use.
