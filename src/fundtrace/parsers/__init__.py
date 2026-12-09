"""Parser registry. Importing a parser module registers it."""
from __future__ import annotations

from pathlib import Path

from .base import StatementParser, UnknownFormatError

_REGISTRY: dict[str, type[StatementParser]] = {}


def register(cls: type[StatementParser]) -> type[StatementParser]:
    if not cls.bank_code:
        raise ValueError(f"{cls.__name__} must set bank_code")
    _REGISTRY[cls.bank_code] = cls
    return cls


def all_parsers() -> dict[str, type[StatementParser]]:
    return dict(_REGISTRY)


def parser_for(path: str | Path) -> StatementParser:
    """Pick the registered parser that recognises this file."""
    p = Path(path)
    for cls in _REGISTRY.values():
        parser = cls()
        if parser.sniff(p):
            return parser
    raise UnknownFormatError(f"no registered parser recognises {p.name}")


__all__ = ["StatementParser", "UnknownFormatError", "register", "all_parsers", "parser_for"]
