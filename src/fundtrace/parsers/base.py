"""Parser plugin interface.

To support a new bank: subclass StatementParser, set `bank_code`, implement
sniff() and parse(), and decorate the class with @register.  Nothing else in
the project needs to change.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from ..schema import ParseResult


class UnknownFormatError(Exception):
    """No registered parser recognised this file."""


class StatementParser(ABC):
    bank_code: str = ""

    @abstractmethod
    def sniff(self, path: Path) -> bool:
        """Return True if this parser recognises the file's layout (read-only look)."""

    @abstractmethod
    def parse(self, path: Path) -> ParseResult:
        """Convert the file into a ParseResult. Must not modify the file.

        Contract (checked by integrity.verify):
          * every physical row is a NormalisedTxn or a SkippedRow
          * raw_row keeps the original cells
          * unmapped columns go to `extras`
          * every conversion is logged in `changes`
        """
