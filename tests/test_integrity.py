"""The integrity checks must actually catch problems, not just pass on good data."""
from __future__ import annotations

from datetime import date
from decimal import Decimal

from fundtrace.integrity import (
    check_balance_continuity,
    check_change_log,
    check_file_unchanged,
    check_row_accounting,
    check_values,
    sha256_file,
    verify,
)
from fundtrace.parsers import StatementParser, all_parsers, register
from fundtrace.schema import ChangeLogEntry, NormalisedTxn, ParseResult, SkippedRow, make_txn_uid


def txn(row, debit=0, credit=0, balance=None, raw=("x",)):
    return NormalisedTxn(
        bank="ALPHA", account_number="1", txn_date=date(2026, 8, 1), narration="n",
        debit=Decimal(debit), credit=Decimal(credit),
        balance=None if balance is None else Decimal(balance),
        source_file="f.csv", source_row=row, raw_row=raw,
    )


def good_result():
    """header + 3 transactions + footer = 5 physical rows."""
    return ParseResult(
        bank="ALPHA", source_file="f.csv", file_sha256="abc", total_source_rows=5,
        transactions=[txn(2, credit=100, balance=100), txn(3, debit=30, balance=70),
                      txn(4, credit=5, balance=75)],
        skipped=[SkippedRow("f.csv", 1, ("h",), "header"), SkippedRow("f.csv", 5, ("e",), "footer")],
    )


def test_good_result_passes():
    assert verify(good_result()).ok


def test_lost_row_is_detected():
    r = good_result()
    r.transactions.pop(1)  # drop row 3
    problems = check_row_accounting(r)
    assert any("row 3" in p and "lost" in p for p in problems)


def test_duplicate_row_is_detected():
    r = good_result()
    r.transactions.append(txn(3, debit=30, balance=70))
    assert any("more than once" in p for p in check_row_accounting(r))


def test_row_outside_file_is_detected():
    r = good_result()
    r.transactions.append(txn(99, credit=1))
    assert any("outside the file" in p for p in check_row_accounting(r))


def test_balance_break_is_detected():
    r = good_result()
    r.transactions[1].balance = Decimal("71")  # should be 70
    problems = check_balance_continuity(r)
    assert len(problems) >= 1 and "row 3" in problems[0]


def test_bad_money_values_are_detected():
    r = good_result()
    r.transactions[0].debit = Decimal(10)  # both debit and credit set
    r.transactions[1].credit = Decimal(-1)
    r.transactions[2].raw_row = ()
    problems = check_values(r)
    assert any("both debit and credit" in p for p in problems)
    assert any("negative" in p for p in problems)
    assert any("raw_row" in p for p in problems)


def test_change_log_must_point_at_real_rows():
    r = good_result()
    r.changes.append(ChangeLogEntry("deadbeef", "txn_date", "01/08/2026", "2026-08-01", "date"))
    assert check_change_log(r)
    r.changes[0].txn_uid = r.transactions[0].txn_uid
    assert not check_change_log(r)


def test_file_tampering_is_detected(tmp_path):
    p = tmp_path / "f.csv"
    p.write_text("a,b\n1,2\n")
    r = good_result()
    r.file_sha256 = sha256_file(p)
    assert not check_file_unchanged(r, p)
    p.write_text("a,b\n1,3\n")
    assert check_file_unchanged(r, p)


def test_uid_is_stable_and_position_based():
    assert make_txn_uid("f.csv", None, 7) == make_txn_uid("f.csv", None, 7)
    assert make_txn_uid("f.csv", None, 7) != make_txn_uid("f.csv", None, 8)
    assert make_txn_uid("f.csv", "S1", 7) != make_txn_uid("f.csv", "S2", 7)


def test_parser_plugin_registration():
    @register
    class DummyParser(StatementParser):
        bank_code = "DUMMY_TEST"

        def sniff(self, path):
            return False

        def parse(self, path):
            raise NotImplementedError

    assert "DUMMY_TEST" in all_parsers()
