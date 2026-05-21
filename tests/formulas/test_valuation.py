"""Tests for valuation formulas."""

from decimal import Decimal

from hypothesis import given
from hypothesis import strategies as st

from pecunia.formulas.valuation import enterprise_value

_AMOUNT = st.decimals(
    min_value=Decimal(0),
    max_value=Decimal("1e12"),
    places=2,
    allow_nan=False,
    allow_infinity=False,
)


def test_enterprise_value_textbook_example() -> None:
    # CFA-style: Market cap 500, debt 200, cash 50 → EV = 650.
    assert enterprise_value(
        market_cap=Decimal(500),
        total_debt=Decimal(200),
        cash=Decimal(50),
    ) == Decimal(650)


def test_enterprise_value_with_minority_and_preferred() -> None:
    # 500 + 200 + 30 + 20 - 50 = 700
    assert enterprise_value(
        market_cap=Decimal(500),
        total_debt=Decimal(200),
        cash=Decimal(50),
        minority_interest=Decimal(30),
        preferred_equity=Decimal(20),
    ) == Decimal(700)


@given(mc=_AMOUNT, debt=_AMOUNT, cash=_AMOUNT)
def test_ev_geq_market_cap_when_net_debt_non_negative(
    mc: Decimal,
    debt: Decimal,
    cash: Decimal,
) -> None:
    # When net debt (debt - cash) ≥ 0, EV must be at least market cap.
    if debt - cash >= 0:
        assert enterprise_value(market_cap=mc, total_debt=debt, cash=cash) >= mc


@given(mc=_AMOUNT, debt=_AMOUNT, cash=_AMOUNT)
def test_ev_monotone_in_debt(mc: Decimal, debt: Decimal, cash: Decimal) -> None:
    # Adding $1 of debt must increase EV by exactly $1.
    base = enterprise_value(market_cap=mc, total_debt=debt, cash=cash)
    plus_one = enterprise_value(market_cap=mc, total_debt=debt + 1, cash=cash)
    assert plus_one - base == Decimal(1)
