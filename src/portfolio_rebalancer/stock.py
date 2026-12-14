from __future__ import annotations

from decimal import Decimal

from portfolio_rebalancer.types import ZERO, NumericInput, to_decimal


class Stock:
    """Represents a tradable equity asset with a last-available market price."""

    def __init__(self, symbol: str, price: NumericInput | None = None) -> None:
        if not isinstance(symbol, str):
            raise TypeError(f"Stock symbol must be a str, got {type(symbol).__name__}")
        normalized = symbol.strip().upper()
        if not normalized:
            raise ValueError("Stock symbol must be a non-empty string")

        self._symbol: str = normalized
        self._price: Decimal | None = None
        if price is not None:
            self.current_price(price)

    @property
    def symbol(self) -> str:
        """Normalized uppercase ticker symbol."""
        return self._symbol

    def current_price(self, last_price: NumericInput | None = None) -> Decimal:
        """Set (if provided) and return the last available price for this stock."""
        if last_price is not None:
            parsed = to_decimal(last_price, f"price for {self._symbol}")
            if parsed <= ZERO:
                raise ValueError(f"Stock price for {self._symbol} must be positive, got {parsed}")
            self._price = parsed

        if self._price is None:
            raise ValueError(f"No current price has been set for stock {self._symbol}")

        return self._price

    def __repr__(self) -> str:
        price_str = str(self._price) if self._price is not None else "unset"
        return f"Stock(symbol={self._symbol!r}, price={price_str})"
