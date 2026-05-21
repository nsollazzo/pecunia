"""Rendering helpers for CLI output.

All CLI commands route results through :func:`render_result` and errors
through :func:`render_error`. The JSON shape is a stable, versioned
contract — see ``AGENTS.md`` for the schema.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Mapping
from decimal import Decimal
from enum import StrEnum
from typing import Any, Final, assert_never

from rich.console import Console
from rich.table import Table

SCHEMA_VERSION: Final = "1"

_stdout = Console()
_stderr = Console(stderr=True)


class OutputFormat(StrEnum):
    """How a computed value should be rendered to the terminal."""

    table = "table"
    json = "json"
    plain = "plain"


def render_result(
    *,
    command: str,
    label: str,
    value: Decimal,
    inputs: Mapping[str, Decimal],
    fmt: OutputFormat = OutputFormat.table,
) -> None:
    """Print a successful command result in the requested format.

    Args:
        command: Dotted command path, e.g. ``"valuation.ev"``.
        label: Human-readable formula name.
        value: The computed result.
        inputs: Echoed input arguments (name -> value) for full
            round-tripping in JSON mode.
        fmt: Output format.
    """
    match fmt:
        case OutputFormat.plain:
            print(value)  # noqa: T201 - CLI output channel
        case OutputFormat.json:
            payload: dict[str, Any] = {
                "schema_version": SCHEMA_VERSION,
                "command": command,
                "formula": label,
                "result": {"value": str(value), "type": "decimal"},
                "inputs": {k: str(v) for k, v in inputs.items()},
            }
            print(json.dumps(payload))  # noqa: T201
        case OutputFormat.table:
            table = Table(show_header=False, box=None, pad_edge=False)
            table.add_column(style="bold")
            table.add_column(style="cyan")
            table.add_row(label, str(value))
            _stdout.print(table)
        case _:  # pragma: no cover - exhaustiveness sentinel
            assert_never(fmt)


def render_error(
    *,
    command: str,
    error_code: str,
    message: str,
    retryable: bool,
    recovery_actions: list[str],
    fmt: OutputFormat,
) -> None:
    """Print a structured error envelope to stderr.

    In JSON mode the envelope is machine-readable; otherwise a short
    human message is written.
    """
    if fmt is OutputFormat.json:
        payload: dict[str, Any] = {
            "schema_version": SCHEMA_VERSION,
            "error_code": error_code,
            "command": command,
            "message": message,
            "retryable": retryable,
            "recovery_actions": recovery_actions,
        }
        print(json.dumps(payload), file=sys.stderr)  # noqa: T201
    else:
        _stderr.print(f"[red]error[/]: {message}")
