"""Schema introspection so AI agents can discover what the CLI can do.

The output of :func:`introspect` is a stable, versioned JSON document —
see ``AGENTS.md`` for the contract.
"""

from __future__ import annotations

import inspect
from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from pecunia import __version__
from pecunia.output import SCHEMA_VERSION

if TYPE_CHECKING:
    from cyclopts import App

# Cyclopts injects help/version meta-commands at every level; their names
# always start with a dash (``-h``, ``--help``, ``--version``).
_INTERNAL_PARAMS: frozenset[str] = frozenset({"fmt"})


@dataclass(frozen=True, slots=True)
class ParameterSchema:
    """One parameter of a CLI command."""

    name: str
    type: str
    required: bool
    default: str | None


@dataclass(frozen=True, slots=True)
class CommandSchema:
    """One leaf command of the CLI."""

    path: tuple[str, ...]
    summary: str
    parameters: tuple[ParameterSchema, ...]


def introspect(app: App) -> dict[str, Any]:
    """Walk the App tree and produce a JSON-ready schema document."""
    commands: list[CommandSchema] = []
    _walk(app, (), commands)
    return {
        "schema_version": SCHEMA_VERSION,
        "name": "pecunia",
        "version": __version__,
        "commands": [
            {
                "path": list(cmd.path),
                "summary": cmd.summary,
                "parameters": [
                    {
                        "name": p.name,
                        "type": p.type,
                        "required": p.required,
                        "default": p.default,
                    }
                    for p in cmd.parameters
                ],
            }
            for cmd in commands
        ],
    }


def _walk(app: App, path: tuple[str, ...], out: list[CommandSchema]) -> None:
    # An App with a `default_command` is the leaf (e.g. `pecunia valuation ev`).
    # Cyclopts also auto-attaches help meta-commands as children; we skip
    # anything whose name starts with a dash.
    if app.default_command is not None:
        out.append(_describe(path, app.default_command))
        return
    for name, child in app.resolved_commands().items():
        if name.startswith("-"):
            continue
        _walk(child, (*path, name), out)


def _describe(path: tuple[str, ...], func: Callable[..., object]) -> CommandSchema:
    sig = inspect.signature(func)
    params: list[ParameterSchema] = []
    for name, p in sig.parameters.items():
        if name in _INTERNAL_PARAMS:
            continue
        ann = p.annotation
        type_str = getattr(ann, "__name__", None) or str(ann)
        has_default = p.default is not inspect.Parameter.empty
        params.append(
            ParameterSchema(
                name=name,
                type=type_str,
                required=not has_default,
                default=str(p.default) if has_default else None,
            ),
        )
    summary = (func.__doc__ or "").strip().split("\n", 1)[0]
    return CommandSchema(path=path, summary=summary, parameters=tuple(params))
