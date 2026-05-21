"""In-process CLI tests using Cyclopts' direct-invocation API.

Subprocess-based tests don't propagate coverage; calling ``app(tokens)``
and ``main(tokens)`` directly does.
"""

from __future__ import annotations

import json
from decimal import Decimal

import pytest

from pecunia.__main__ import _guess_command, _wants_json, main
from pecunia.cli import app


def test_app_help_lists_subcommands(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        app(["--help"])
    out = capsys.readouterr().out
    assert "valuation" in out
    assert "cash-flow" in out
    assert "schema" in out


def _invoke(*tokens: str) -> None:
    """Call ``app(tokens)`` and absorb its post-success ``SystemExit(0)``."""
    with pytest.raises(SystemExit) as excinfo:
        app(list(tokens))
    assert excinfo.value.code == 0


def test_ev_json_round_trips_inputs(capsys: pytest.CaptureFixture[str]) -> None:
    _invoke(
        "valuation",
        "ev",
        "--market-cap",
        "500",
        "--total-debt",
        "200",
        "--cash",
        "50",
        "--format",
        "json",
    )
    payload = json.loads(capsys.readouterr().out)
    assert payload["schema_version"] == "1"
    assert payload["command"] == "valuation.ev"
    assert payload["result"] == {"value": "650", "type": "decimal"}
    assert payload["inputs"]["market_cap"] == "500"
    assert payload["inputs"]["minority_interest"] == "0"  # default echoed too


def test_ev_plain_format_prints_bare_value(capsys: pytest.CaptureFixture[str]) -> None:
    _invoke(
        "valuation",
        "ev",
        "--market-cap",
        "500",
        "--total-debt",
        "200",
        "--cash",
        "50",
        "--format",
        "plain",
    )
    assert capsys.readouterr().out.strip() == "650"


def test_fcf_table_format_default(capsys: pytest.CaptureFixture[str]) -> None:
    _invoke("cash-flow", "fcf", "--operating-cash-flow", "100", "--capital-expenditures", "30")
    out = capsys.readouterr().out
    assert "Free Cash Flow" in out
    assert "70" in out


def test_schema_command_lists_real_commands(capsys: pytest.CaptureFixture[str]) -> None:
    _invoke("schema")
    payload = json.loads(capsys.readouterr().out)
    paths = [tuple(c["path"]) for c in payload["commands"]]
    assert ("valuation", "ev") in paths
    assert ("cash-flow", "fcf") in paths
    assert ("schema",) in paths


def test_main_success_exits_zero(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as excinfo:
        main(
            [
                "valuation",
                "ev",
                "--market-cap",
                "1",
                "--total-debt",
                "0",
                "--cash",
                "0",
                "--format",
                "plain",
            ]
        )
    assert excinfo.value.code == 0
    assert capsys.readouterr().out.strip() == "1"


def test_main_usage_error_envelope_json(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as excinfo:
        main(
            [
                "valuation",
                "ev",
                "--market-cap",
                "foo",
                "--total-debt",
                "0",
                "--cash",
                "0",
                "--format",
                "json",
            ]
        )
    assert excinfo.value.code == 2
    err = json.loads(capsys.readouterr().err)
    assert err["error_code"] == "usage_error"
    assert err["command"] == "valuation.ev"
    assert err["retryable"] is False


def test_main_usage_error_human_format(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as excinfo:
        main(["valuation", "ev", "--market-cap", "foo", "--total-debt", "0", "--cash", "0"])
    assert excinfo.value.code == 2
    captured = capsys.readouterr()
    # Rich console writes to stderr; envelope should NOT be JSON here.
    assert "error" in captured.err.lower()
    assert "schema_version" not in captured.err


def test_main_internal_error_envelope(
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Force the formula to raise something that is *not* in _USAGE_ERRORS.
    msg = "boom"

    def boom(**_: Decimal) -> Decimal:
        raise RuntimeError(msg)

    monkeypatch.setattr("pecunia.cli.enterprise_value", boom)
    with pytest.raises(SystemExit) as excinfo:
        main(
            [
                "valuation",
                "ev",
                "--market-cap",
                "1",
                "--total-debt",
                "0",
                "--cash",
                "0",
                "--format",
                "json",
            ]
        )
    assert excinfo.value.code == 1
    err = json.loads(capsys.readouterr().err)
    assert err["error_code"] == "internal_error"
    assert "boom" in err["message"]


@pytest.mark.parametrize(
    ("argv", "expected_json"),
    [
        (["--format", "json"], True),
        (["-f", "json"], True),
        (["--format=json"], True),
        (["-f=json"], True),
        (["--format", "plain"], False),
        ([], False),
    ],
)
def test_wants_json_detection(argv: list[str], expected_json: bool) -> None:
    assert _wants_json(argv) is expected_json


def test_guess_command_from_argv() -> None:
    assert _guess_command(["valuation", "ev", "--market-cap", "1"]) == "valuation.ev"
    assert _guess_command(["--help"]) == "?"
    assert _guess_command([]) == "?"
