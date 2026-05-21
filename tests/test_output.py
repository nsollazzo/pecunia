"""Direct unit tests for the render_* helpers."""

from __future__ import annotations

import json
from decimal import Decimal

import pytest

from pecunia.output import SCHEMA_VERSION, OutputFormat, render_error, render_result


def test_render_result_plain(capsys: pytest.CaptureFixture[str]) -> None:
    render_result(
        command="valuation.ev",
        label="Enterprise Value",
        value=Decimal(650),
        inputs={"market_cap": Decimal(500)},
        fmt=OutputFormat.plain,
    )
    assert capsys.readouterr().out.strip() == "650"


def test_render_result_json(capsys: pytest.CaptureFixture[str]) -> None:
    render_result(
        command="cash-flow.fcf",
        label="Free Cash Flow",
        value=Decimal(70),
        inputs={"operating_cash_flow": Decimal(100), "capital_expenditures": Decimal(30)},
        fmt=OutputFormat.json,
    )
    payload = json.loads(capsys.readouterr().out)
    assert payload == {
        "schema_version": SCHEMA_VERSION,
        "command": "cash-flow.fcf",
        "formula": "Free Cash Flow",
        "result": {"value": "70", "type": "decimal"},
        "inputs": {"operating_cash_flow": "100", "capital_expenditures": "30"},
    }


def test_render_result_table(capsys: pytest.CaptureFixture[str]) -> None:
    render_result(
        command="valuation.ev",
        label="Enterprise Value",
        value=Decimal(650),
        inputs={"market_cap": Decimal(500)},
        fmt=OutputFormat.table,
    )
    out = capsys.readouterr().out
    assert "Enterprise Value" in out
    assert "650" in out


def test_render_error_json(capsys: pytest.CaptureFixture[str]) -> None:
    render_error(
        command="valuation.ev",
        error_code="usage_error",
        message="bad input",
        retryable=False,
        recovery_actions=["pecunia schema --json"],
        fmt=OutputFormat.json,
    )
    err = json.loads(capsys.readouterr().err)
    assert err == {
        "schema_version": SCHEMA_VERSION,
        "error_code": "usage_error",
        "command": "valuation.ev",
        "message": "bad input",
        "retryable": False,
        "recovery_actions": ["pecunia schema --json"],
    }


def test_render_error_human(capsys: pytest.CaptureFixture[str]) -> None:
    render_error(
        command="valuation.ev",
        error_code="usage_error",
        message="bad input",
        retryable=False,
        recovery_actions=[],
        fmt=OutputFormat.table,
    )
    captured = capsys.readouterr()
    assert "bad input" in captured.err
    assert "schema_version" not in captured.err
