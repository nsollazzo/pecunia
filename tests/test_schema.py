"""Tests for the schema-introspection module."""

from __future__ import annotations

from pecunia import __version__
from pecunia.cli import app
from pecunia.output import SCHEMA_VERSION
from pecunia.schema import introspect


def test_introspect_includes_all_leaf_commands() -> None:
    doc = introspect(app)
    assert doc["schema_version"] == SCHEMA_VERSION
    assert doc["name"] == "pecunia"
    assert doc["version"] == __version__

    paths = {tuple(c["path"]) for c in doc["commands"]}
    assert ("valuation", "ev") in paths
    assert ("cash-flow", "fcf") in paths
    assert ("schema",) in paths


def test_introspect_excludes_help_meta_commands() -> None:
    doc = introspect(app)
    for cmd in doc["commands"]:
        for segment in cmd["path"]:
            assert not segment.startswith("-"), f"meta-command leaked: {cmd['path']}"


def test_introspect_marks_required_and_optional_parameters() -> None:
    doc = introspect(app)
    ev_cmd = next(c for c in doc["commands"] if tuple(c["path"]) == ("valuation", "ev"))
    params_by_name = {p["name"]: p for p in ev_cmd["parameters"]}

    # Required: no default in cli.py signature.
    assert params_by_name["market_cap"]["required"] is True
    assert params_by_name["market_cap"]["default"] is None

    # Optional: has a Decimal(0) default.
    assert params_by_name["minority_interest"]["required"] is False
    assert params_by_name["minority_interest"]["default"] == "0"


def test_introspect_omits_internal_fmt_parameter() -> None:
    doc = introspect(app)
    for cmd in doc["commands"]:
        assert "fmt" not in {p["name"] for p in cmd["parameters"]}


def test_introspect_summary_is_first_line_of_docstring() -> None:
    doc = introspect(app)
    ev_cmd = next(c for c in doc["commands"] if tuple(c["path"]) == ("valuation", "ev"))
    assert ev_cmd["summary"].startswith("Enterprise Value")
