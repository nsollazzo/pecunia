"""Entrypoint so ``python -m pecunia`` (and the ``pecunia`` script) work.

Translates Cyclopts parser/validation errors into our structured error
envelope when the caller asks for ``--format json`` — agents get a
machine-readable failure instead of free-form stderr text.
"""

from __future__ import annotations

import decimal
import sys
from typing import NoReturn

from cyclopts.exceptions import CycloptsError

from pecunia.cli import app
from pecunia.output import OutputFormat, render_error

# Coercion errors raised by Cyclopts (or by stdlib type constructors it
# delegates to) when CLI arguments are the wrong type. All of these are
# user-input failures, not internal bugs, so they map to ``usage_error``.
_USAGE_ERRORS: tuple[type[BaseException], ...] = (
    CycloptsError,
    ValueError,
    TypeError,
    decimal.InvalidOperation,
)

_USAGE_EXIT = 2
_INTERNAL_EXIT = 1


def _wants_json(argv: list[str]) -> bool:
    """Detect ``--format json`` / ``-f json`` ahead of Cyclopts parsing."""
    flags = ("--format", "-f")
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg in flags and i + 1 < len(argv):
            return argv[i + 1] == "json"
        for flag in flags:
            if arg.startswith(flag + "="):
                return arg.split("=", 1)[1] == "json"
        i += 1
    return False


def _guess_command(argv: list[str]) -> str:
    """Best-effort dotted command path from raw argv (used for error envelopes)."""
    parts: list[str] = []
    for arg in argv:
        if arg.startswith("-"):
            break
        parts.append(arg)
    return ".".join(parts) if parts else "?"


def main(argv: list[str] | None = None) -> NoReturn:
    """Run the CLI and translate errors. Always exits the process."""
    raw = sys.argv[1:] if argv is None else argv
    json_mode = _wants_json(raw)
    fmt = OutputFormat.json if json_mode else OutputFormat.table
    try:
        app(raw)
    except SystemExit:
        raise
    except _USAGE_ERRORS as exc:
        render_error(
            command=_guess_command(raw),
            error_code="usage_error",
            message=f"{type(exc).__name__}: {exc}" if str(exc) else type(exc).__name__,
            retryable=False,
            recovery_actions=["pecunia schema --json", "pecunia --help"],
            fmt=fmt,
        )
        sys.exit(_USAGE_EXIT)
    except Exception as exc:  # noqa: BLE001 - top-level safety net for agents
        render_error(
            command=_guess_command(raw),
            error_code="internal_error",
            message=f"{type(exc).__name__}: {exc}",
            retryable=False,
            recovery_actions=["pecunia schema --json"],
            fmt=fmt,
        )
        sys.exit(_INTERNAL_EXIT)
    sys.exit(0)  # pragma: no cover - Cyclopts always exits inside app(), but be defensive


if __name__ == "__main__":
    main()
