from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from enum import StrEnum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from portfolio_rebalancer.stock import Stock

NumericInput = Decimal | int | str | float

ZERO = Decimal("0")
ONE = Decimal("1")


def to_decimal(value: NumericInput, field_name: str) -> Decimal:
    """Convert a numeric input to a finite Decimal without float binary drift."""
    if isinstance(value, bool) or not isinstance(value, (Decimal, int, float, str)):
        raise ValueError(f"{field_name} must be a finite number, got {type(value).__name__}")

    try:
        parsed = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValueError(f"{field_name} must be a valid number: {value!r}") from exc

    if not parsed.is_finite():
        raise ValueError(f"{field_name} must be finite, got {value!r}")

    return ZERO if parsed == ZERO else parsed


class TradeSide(StrEnum):
    """Direction of a rebalance trade."""

    SELL = "SELL"
    BUY = "BUY"


@dataclass(frozen=True)
class TradeOrder:
    """Immutable recommendation to buy or sell a specific stock."""

    stock: Stock
    side: TradeSide
    shares: Decimal
    amount: Decimal
    current_weight: Decimal
    target_weight: Decimal


@dataclass(frozen=True)
class RebalanceResult:
    """Immutable output of a portfolio rebalance calculation."""

    total_value: Decimal
    orders: tuple[TradeOrder, ...]

    @property
    def sells(self) -> tuple[TradeOrder, ...]:
        """Return only SELL orders."""
        return tuple(order for order in self.orders if order.side is TradeSide.SELL)

    @property
    def buys(self) -> tuple[TradeOrder, ...]:
        """Return only BUY orders."""
        return tuple(order for order in self.orders if order.side is TradeSide.BUY)
