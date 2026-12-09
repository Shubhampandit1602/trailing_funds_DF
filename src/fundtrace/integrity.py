"""Integrity checks: prove nothing was lost or altered during normalisation.

These run on every ParseResult.  A parser is only accepted if verify() says ok.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path

from .schema import ParseResult


def sha256_file(path: str | Path) -> str:
    """Hash of a file's bytes, used to show the original evidence was not touched."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_row_accounting(result: ParseResult) -> list[str]:
    """Every physical row 1..N must be a transaction or a skipped row, exactly once."""
    problems: list[str] = []
    seen: dict[int, list[str]] = {}
    for t in result.transactions:
        seen.setdefault(t.source_row, []).append("transaction")
    for s in result.skipped:
        seen.setdefault(s.source_row, []).append(f"skipped:{s.reason}")

    for row in range(1, result.total_source_rows + 1):
        kinds = seen.get(row, [])
        if not kinds:
            problems.append(f"row {row}: lost (neither a transaction nor a skipped row)")
        elif len(kinds) > 1:
            problems.append(f"row {row}: accounted for more than once {kinds}")
    for row in sorted(set(seen) - set(range(1, result.total_source_rows + 1))):
        problems.append(f"row {row}: outside the file (1..{result.total_source_rows})")
    return problems


def check_values(result: ParseResult) -> list[str]:
    """Basic sanity on money fields."""
    problems: list[str] = []
    for t in result.transactions:
        if t.debit < 0 or t.credit < 0:
            problems.append(f"row {t.source_row}: negative debit/credit")
        if t.debit > 0 and t.credit > 0:
            problems.append(f"row {t.source_row}: both debit and credit are non-zero")
        if not t.raw_row:
            problems.append(f"row {t.source_row}: original row (raw_row) was not kept")
    return problems


def check_balance_continuity(result: ParseResult) -> list[str]:
    """previous balance + credit - debit must equal this row's balance."""
    problems: list[str] = []
    txns = sorted(result.transactions, key=lambda t: t.source_row)
    prev = None
    for t in txns:
        if t.balance is None:
            prev = None
            continue
        if prev is not None and prev.balance is not None:
            expected = prev.balance + t.credit - t.debit
            if expected != t.balance:
                diff = t.balance - expected
                problems.append(
                    f"row {t.source_row}: balance {t.balance} but expected {expected} (off by {diff})"
                )
        prev = t
    return problems


def check_change_log(result: ParseResult) -> list[str]:
    """Every change-log entry must point at a real transaction."""
    uids = {t.txn_uid for t in result.transactions}
    return [
        f"change log refers to unknown txn_uid {c.txn_uid} (field {c.field})"
        for c in result.changes
        if c.txn_uid not in uids
    ]


def check_file_unchanged(result: ParseResult, path: str | Path) -> list[str]:
    """The original file must still hash to what was recorded at parse time."""
    if sha256_file(path) != result.file_sha256:
        return [f"{path}: file hash differs from the one recorded at parse time"]
    return []


@dataclass
class IntegrityReport:
    ok: bool
    problems: list[str] = field(default_factory=list)


def verify(result: ParseResult, path: str | Path | None = None) -> IntegrityReport:
    problems = (
        check_row_accounting(result)
        + check_values(result)
        + check_balance_continuity(result)
        + check_change_log(result)
    )
    if path is not None:
        problems += check_file_unchanged(result, path)
    return IntegrityReport(ok=not problems, problems=problems)


# Re-exported so callers can build expected values without importing decimal themselves.
ZERO = Decimal("0")
