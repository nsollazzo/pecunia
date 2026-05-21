"""Valuation formulas."""

from __future__ import annotations

from decimal import Decimal

__all__ = ["enterprise_value"]

_ZERO = Decimal(0)


def enterprise_value(
    market_cap: Decimal,
    total_debt: Decimal,
    cash: Decimal,
    minority_interest: Decimal = _ZERO,
    preferred_equity: Decimal = _ZERO,
) -> Decimal:
    """Compute Enterprise Value (EV).

    EV = Market Cap + Total Debt + Minority Interest + Preferred Equity - Cash

    Args:
        market_cap: Equity market capitalisation.
        total_debt: Short- and long-term interest-bearing debt.
        cash: Cash and cash equivalents.
        minority_interest: Non-controlling interest on the balance sheet.
        preferred_equity: Carrying value of preferred shares.

    Returns:
        Enterprise value as a :class:`Decimal`.
    """
    return market_cap + total_debt + minority_interest + preferred_equity - cash
