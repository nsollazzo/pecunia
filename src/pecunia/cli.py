"""Cyclopts CLI surface.

Subcommands are grouped by formula category (valuation, cash-flow, …) and
each command is a thin wrapper that delegates the arithmetic to
:mod:`pecunia.formulas` and the rendering to :mod:`pecunia.output`.
"""

from __future__ import annotations

import json
from decimal import Decimal
from typing import Annotated

from cyclopts import App, Parameter

from pecunia import __version__
from pecunia.formulas.cash_flow import free_cash_flow
from pecunia.formulas.valuation import enterprise_value
from pecunia.output import OutputFormat, render_result
from pecunia.schema import introspect

# ``exit_on_error=False`` lets ``__main__`` translate Cyclopts errors into
# our own structured envelopes instead of Cyclopts' built-in stderr text.
app = App(
    name="pecunia",
    help="Blazing-fast, type-safe CLI for finance and quant formulas.",
    version=__version__,
    exit_on_error=False,
    help_on_error=False,
)

valuation = App(name="valuation", help="Valuation formulas (EV, DCF, multiples, …).")
cash_flow = App(name="cash-flow", help="Cash-flow formulas (FCF, FCFE, FCFF, …).")

app.command(valuation)
app.command(cash_flow)

FormatOption = Annotated[
    OutputFormat,
    Parameter(name=["--format", "-f"], help="Output format (json for agents)."),
]


@valuation.command
def ev(
    market_cap: Decimal,
    total_debt: Decimal,
    cash: Decimal,
    minority_interest: Decimal = Decimal(0),
    preferred_equity: Decimal = Decimal(0),
    fmt: FormatOption = OutputFormat.table,
) -> None:
    """Enterprise Value = Market Cap + Debt + Minority + Preferred - Cash."""
    result = enterprise_value(
        market_cap=market_cap,
        total_debt=total_debt,
        cash=cash,
        minority_interest=minority_interest,
        preferred_equity=preferred_equity,
    )
    render_result(
        command="valuation.ev",
        label="Enterprise Value",
        value=result,
        inputs={
            "market_cap": market_cap,
            "total_debt": total_debt,
            "cash": cash,
            "minority_interest": minority_interest,
            "preferred_equity": preferred_equity,
        },
        fmt=fmt,
    )


@cash_flow.command
def fcf(
    operating_cash_flow: Decimal,
    capital_expenditures: Decimal,
    fmt: FormatOption = OutputFormat.table,
) -> None:
    """Free Cash Flow = Operating Cash Flow - Capital Expenditures."""
    result = free_cash_flow(
        operating_cash_flow=operating_cash_flow,
        capital_expenditures=capital_expenditures,
    )
    render_result(
        command="cash-flow.fcf",
        label="Free Cash Flow",
        value=result,
        inputs={
            "operating_cash_flow": operating_cash_flow,
            "capital_expenditures": capital_expenditures,
        },
        fmt=fmt,
    )


@app.command
def schema() -> None:
    """Print the CLI's command schema as JSON (for AI agents)."""
    print(json.dumps(introspect(app)))  # noqa: T201
