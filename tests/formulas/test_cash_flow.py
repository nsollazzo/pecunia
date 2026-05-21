"""Tests for cash-flow formulas."""

from decimal import Decimal

from hypothesis import given
from hypothesis import strategies as st

from pecunia.formulas.cash_flow import free_cash_flow

_NON_NEG = st.decimals(
    min_value=Decimal(0),
    max_value=Decimal("1e12"),
    places=2,
    allow_nan=False,
    allow_infinity=False,
)
_ANY = st.decimals(
    min_value=Decimal("-1e12"),
    max_value=Decimal("1e12"),
    places=2,
    allow_nan=False,
    allow_infinity=False,
)


def test_free_cash_flow_textbook_example() -> None:
    # OCF 100, CapEx 30 → FCF 70.
    assert free_cash_flow(
        operating_cash_flow=Decimal(100),
        capital_expenditures=Decimal(30),
    ) == Decimal(70)


@given(ocf=_ANY, capex=_NON_NEG)
def test_free_cash_flow_identity(ocf: Decimal, capex: Decimal) -> None:
    # FCF must satisfy the identity FCF = OCF - CapEx exactly.
    assert free_cash_flow(ocf, capex) == ocf - capex
