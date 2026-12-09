"""Common schema for normalised bank-statement rows.

Core rule: nothing is ever deleted.

Every physical row of every source file ends up as exactly one of:
  * a NormalisedTxn   (a real transaction), or
  * a SkippedRow      (letterhead, header, blank line, footer ... with a reason).

So  len(transactions) + len(skipped) == total_source_rows  must always hold,
and integrity.py checks it.  Any original column that has no standard field is
kept in `extras`, and the untouched original cells are kept in `raw_row`.
Every conversion (date reformatted, amount split, ...) is written to the change log.

Money is Decimal, never float.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

# Why a physical row was not turned into a transaction.
SKIP_REASONS = ("preamble", "header", "blank", "footer")

# The standard fields every parser must fill (the "common structure").
STANDARD_FIELDS = (
    "bank",
    "account_number",
    "txn_date",
    "value_date",
    "narration",
    "ref_no",
    "debit",
    "credit",
    "balance",
    "account_holder",
)

# Lineage fields: where this row came from.
LINEAGE_FIELDS = ("source_file", "source_sheet", "source_row", "raw_row", "txn_uid")


def make_txn_uid(source_file: str, source_sheet: str | None, source_row: int) -> str:
    """Stable id for a row: the same file position always gives the same uid."""
    key = f"{source_file}|{source_sheet or ''}|{source_row}"
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]


@dataclass
class NormalisedTxn:
    # ---- standard fields -------------------------------------------------
    bank: str
    account_number: str
    txn_date: date
    narration: str
    debit: Decimal
    credit: Decimal
    balance: Decimal | None
    ref_no: str = ""
    value_date: date | None = None
    account_holder: str = ""

    # ---- original columns that have no standard field --------------------
    extras: dict[str, str] = field(default_factory=dict)

    # ---- lineage ---------------------------------------------------------
    source_file: str = ""
    source_sheet: str | None = None
    source_row: int = 0  # 1-based physical row/line number in the original file
    raw_row: tuple[str, ...] = ()  # the original cells, exactly as read
    txn_uid: str = ""

    def __post_init__(self) -> None:
        if not self.txn_uid:
            self.txn_uid = make_txn_uid(self.source_file, self.source_sheet, self.source_row)

    @property
    def signed_amount(self) -> Decimal:
        """Money in is positive, money out is negative."""
        return self.credit - self.debit


@dataclass
class ChangeLogEntry:
    """One conversion applied to one value, so the output can be defended as evidence."""

    txn_uid: str
    field: str
    original: str
    normalised: str
    rule: str  # e.g. "date: DD/MM/YYYY -> ISO"


@dataclass
class SkippedRow:
    """A physical row that is not a transaction. Kept, never dropped."""

    source_file: str
    source_row: int
    raw_row: tuple[str, ...]
    reason: str
    source_sheet: str | None = None

    def __post_init__(self) -> None:
        if self.reason not in SKIP_REASONS:
            raise ValueError(f"unknown skip reason {self.reason!r}; use one of {SKIP_REASONS}")


@dataclass
class ParseResult:
    """Everything one parser produced from one source file."""

    bank: str
    source_file: str
    file_sha256: str  # hash of the original file, taken before any processing
    total_source_rows: int  # physical rows in the original file
    transactions: list[NormalisedTxn] = field(default_factory=list)
    skipped: list[SkippedRow] = field(default_factory=list)
    changes: list[ChangeLogEntry] = field(default_factory=list)
