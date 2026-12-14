from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal

from portfolio_rebalancer.stock import Stock
from portfolio_rebalancer.types import (
    ONE,
    ZERO,
    NumericInput,
    RebalanceResult,
    TradeOrder,
    TradeSide,
    to_decimal,
)


class Portfolio:
    """Manages a collection of held stocks and target allocations for rebalancing."""

    def __init__(
        self,
        holdings: Mapping[Stock, NumericInput] | None = None,
        allocations: Mapping[Stock, NumericInput] | None = None,
    ) -> None:
        self._stocks: dict[str, Stock] = {}
        self._holdings: dict[str, Decimal] = {}
        self._allocations: dict[str, Decimal] = {}

        if holdings is not None:
            self._load_holdings(holdings)
        if allocations is not None:
            self._load_allocations(allocations)

    def _register_stock(self, stock: Stock) -> str:
        if not isinstance(stock, Stock):
            raise TypeError(f"Expected Stock instance, got {type(stock).__name__}")
        existing = self._stocks.get(stock.symbol)
        if existing is not None and existing is not stock:
            raise ValueError(f"Duplicate symbol {stock.symbol!r} with distinct Stock instances")
        self._stocks[stock.symbol] = stock
        return stock.symbol

    def _load_holdings(self, holdings: Mapping[Stock, NumericInput]) -> None:
        for stock, raw_shares in holdings.items():
            symbol = self._register_stock(stock)
            shares = to_decimal(raw_shares, f"shares for {symbol}")
            if shares < ZERO:
                raise ValueError(f"Holding shares for {symbol} cannot be negative, got {shares}")
            self._holdings[symbol] = shares

    def _load_allocations(self, allocations: Mapping[Stock, NumericInput]) -> None:
        total_weight = ZERO
        for stock, raw_weight in allocations.items():
            symbol = self._register_stock(stock)
            weight = to_decimal(raw_weight, f"allocation weight for {symbol}")
            if weight < ZERO or weight > ONE:
                raise ValueError(
                    f"Allocation weight for {symbol} must be between 0 and 1, got {weight}"
                )
            self._allocations[symbol] = weight
            total_weight += weight

        if total_weight != ONE:
            raise ValueError(f"Target allocations must sum to 1, got {total_weight}")

    @property
    def holdings(self) -> dict[Stock, Decimal]:
        """Return a defensive copy of current holdings."""
        return {self._stocks[symbol]: shares for symbol, shares in self._holdings.items()}

    @property
    def allocations(self) -> dict[Stock, Decimal]:
        """Return a defensive copy of target allocations."""
        return {self._stocks[symbol]: weight for symbol, weight in self._allocations.items()}

    def total_value(self) -> Decimal:
        """Compute total current market value of all held positions."""
        return sum(
            (shares * self._stocks[symbol].current_price() for symbol, shares in self._holdings.items()),
            ZERO,
        )

    def rebalance(self, min_trade_amount: NumericInput = ZERO) -> RebalanceResult:
        """Compute SELL and BUY orders needed to match the portfolio's target allocation.

        Note: Setting min_trade_amount > 0 filters small individual orders and may cause
        total BUY and SELL amounts to differ slightly.
        """
        if not self._allocations:
            raise ValueError("Cannot rebalance portfolio without target allocations")

        threshold = to_decimal(min_trade_amount, "min_trade_amount")
        if threshold < ZERO:
            raise ValueError(f"min_trade_amount cannot be negative, got {threshold}")

        prices = {symbol: stock.current_price() for symbol, stock in self._stocks.items()}
        total = sum(
            (shares * prices[symbol] for symbol, shares in self._holdings.items()),
            ZERO,
        )
        if total == ZERO:
            return RebalanceResult(total_value=ZERO, orders=())

        orders = self._build_orders(total, threshold, prices)
        return RebalanceResult(total_value=total, orders=tuple(orders))

    def _build_orders(
        self, total: Decimal, threshold: Decimal, prices: Mapping[str, Decimal]
    ) -> list[TradeOrder]:
        sells: list[TradeOrder] = []
        buys: list[TradeOrder] = []

        for symbol in sorted(self._stocks):
            order = self._order_for_symbol(symbol, total, threshold, prices[symbol])
            if order is None:
                continue
            if order.side is TradeSide.SELL:
                sells.append(order)
            else:
                buys.append(order)

        return sells + buys

    def _order_for_symbol(
        self, symbol: str, total: Decimal, threshold: Decimal, price: Decimal
    ) -> TradeOrder | None:
        stock = self._stocks[symbol]
        shares = self._holdings.get(symbol, ZERO)
        target_weight = self._allocations.get(symbol, ZERO)

        current_value = shares * price
        target_value = total * target_weight
        delta_value = target_value - current_value

        if delta_value == ZERO or abs(delta_value) <= threshold:
            return None

        side = TradeSide.BUY if delta_value > ZERO else TradeSide.SELL
        trade_amount = abs(delta_value)
        trade_shares = trade_amount / price

        return TradeOrder(
            stock=stock,
            side=side,
            shares=trade_shares,
            amount=trade_amount,
            current_weight=current_value / total,
            target_weight=target_weight,
        )
