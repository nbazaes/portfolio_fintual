from decimal import Decimal

import pytest

from portfolio_rebalancer import Portfolio, Stock, TradeSide


class TestPortfolioRebalance:
    def test_rebalances_meta_and_aapl_to_40_60_allocation(self) -> None:
        # Arrange: META $600 (60%), AAPL $400 (40%) -> total $1000
        # Target:  META 40% ($400), AAPL 60% ($600)
        # Expect:  SELL 2 META ($200), BUY 1 AAPL ($200)
        meta = Stock("META", price="100")
        aapl = Stock("AAPL", price="200")
        portfolio = Portfolio(
            holdings={meta: 6, aapl: 2},
            allocations={meta: Decimal("0.40"), aapl: Decimal("0.60")},
        )

        # Act
        result = portfolio.rebalance()

        # Assert
        assert result.total_value == Decimal("1000")
        assert len(result.orders) == 2

        # SELL comes before BUY
        sell_order, buy_order = result.orders
        assert sell_order.stock is meta
        assert sell_order.side is TradeSide.SELL
        assert sell_order.shares == Decimal("2")
        assert sell_order.amount == Decimal("200")
        assert sell_order.current_weight == Decimal("0.6")
        assert sell_order.target_weight == Decimal("0.40")

        assert buy_order.stock is aapl
        assert buy_order.side is TradeSide.BUY
        assert buy_order.shares == Decimal("1")
        assert buy_order.amount == Decimal("200")
        assert buy_order.current_weight == Decimal("0.4")
        assert buy_order.target_weight == Decimal("0.60")

        # Self-financing invariant: total buys == total sells
        assert sum(o.amount for o in result.sells) == sum(o.amount for o in result.buys)

    def test_returns_no_orders_when_already_balanced(self) -> None:
        # Arrange
        meta = Stock("META", price="100")
        aapl = Stock("AAPL", price="200")
        portfolio = Portfolio(
            holdings={meta: 4, aapl: 3},  # $400 META (40%), $600 AAPL (60%)
            allocations={meta: "0.40", aapl: "0.60"},
        )

        # Act
        result = portfolio.rebalance()

        # Assert
        assert result.total_value == Decimal("1000")
        assert result.orders == ()
        assert result.sells == ()
        assert result.buys == ()

    def test_buys_allocated_stock_not_currently_held(self) -> None:
        # Arrange: hold 100% META ($1000), target 40% META / 60% AAPL
        meta = Stock("META", price="100")
        aapl = Stock("AAPL", price="150")
        portfolio = Portfolio(
            holdings={meta: 10},
            allocations={meta: "0.40", aapl: "0.60"},
        )

        # Act
        result = portfolio.rebalance()

        # Assert
        assert result.total_value == Decimal("1000")
        assert len(result.sells) == 1
        assert len(result.buys) == 1
        assert result.sells[0].stock is meta
        assert result.sells[0].shares == Decimal("6")
        assert result.buys[0].stock is aapl
        assert result.buys[0].shares == Decimal("4")
        assert result.buys[0].current_weight == Decimal("0")

    def test_sells_entire_position_for_unallocated_held_stock(self) -> None:
        # Arrange: hold GOOG ($500) + META ($500), target 100% META
        meta = Stock("META", price="100")
        goog = Stock("GOOG", price="250")
        portfolio = Portfolio(
            holdings={meta: 5, goog: 2},
            allocations={meta: "1.0"},
        )

        # Act
        result = portfolio.rebalance()

        # Assert
        assert len(result.sells) == 1
        assert result.sells[0].stock is goog
        assert result.sells[0].shares == Decimal("2")
        assert result.sells[0].amount == Decimal("500")
        assert result.sells[0].target_weight == Decimal("0")

        assert len(result.buys) == 1
        assert result.buys[0].stock is meta
        assert result.buys[0].shares == Decimal("5")
        assert result.buys[0].amount == Decimal("500")

    def test_empty_or_zero_value_portfolio_returns_empty_orders(self) -> None:
        # Arrange
        meta = Stock("META", price="100")
        aapl = Stock("AAPL", price="200")
        portfolio = Portfolio(
            holdings={meta: 0},
            allocations={meta: "0.4", aapl: "0.6"},
        )

        # Act
        result = portfolio.rebalance()

        # Assert
        assert result.total_value == Decimal("0")
        assert result.orders == ()

    def test_reflects_updated_current_price_dynamically(self) -> None:
        # Arrange: initially balanced at $400 META, $600 AAPL
        meta = Stock("META", price="100")
        aapl = Stock("AAPL", price="200")
        portfolio = Portfolio(
            holdings={meta: 4, aapl: 3},
            allocations={meta: "0.40", aapl: "0.60"},
        )
        assert portfolio.rebalance().orders == ()

        # Act: META doubles to $200 -> META $800, AAPL $600, total $1400
        # Target: META $560 (sell $240 = 1.2 shares), AAPL $840 (buy $240 = 1.2 shares)
        meta.current_price("200")
        result = portfolio.rebalance()

        # Assert
        assert result.total_value == Decimal("1400")
        assert result.sells[0].stock is meta
        assert result.sells[0].shares == Decimal("1.2")
        assert result.sells[0].amount == Decimal("240")
        assert result.buys[0].stock is aapl
        assert result.buys[0].shares == Decimal("1.2")
        assert result.buys[0].amount == Decimal("240")

    def test_handles_fractional_shares_with_repeating_decimals(self) -> None:
        # Arrange: exact $100 in META ($1/sh), target 50/50 with AAPL ($3/sh) -> buy 50/3 shares
        meta = Stock("META", price="1")
        aapl = Stock("AAPL", price="3")
        portfolio = Portfolio(
            holdings={meta: 100},
            allocations={meta: "0.5", aapl: "0.5"},
        )

        # Act
        result = portfolio.rebalance()

        # Assert
        assert len(result.sells) == 1
        assert len(result.buys) == 1
        assert result.sells[0].amount == Decimal("50")
        assert result.buys[0].amount == Decimal("50")
        assert result.buys[0].shares == Decimal("50") / Decimal("3")

    def test_min_trade_amount_skips_dust_trades(self) -> None:
        # Arrange: META $400.50, AAPL $599.50 -> delta is $0.50 each
        meta = Stock("META", price="100")
        aapl = Stock("AAPL", price="100")
        portfolio = Portfolio(
            holdings={meta: "4.005", aapl: "5.995"},
            allocations={meta: "0.40", aapl: "0.60"},
        )

        # Act
        result = portfolio.rebalance(min_trade_amount="1.00")

        # Assert
        assert result.orders == ()

    def test_orders_sorted_sells_first_then_buys_alphabetically(self) -> None:
        # Arrange: ZZZ and AAA overweight, MMM and BBB underweight
        aaa = Stock("AAA", price="100")
        bbb = Stock("BBB", price="100")
        mmm = Stock("MMM", price="100")
        zzz = Stock("ZZZ", price="100")
        portfolio = Portfolio(
            holdings={zzz: 4, aaa: 4, mmm: 1, bbb: 1},
            allocations={aaa: "0.25", bbb: "0.25", mmm: "0.25", zzz: "0.25"},
        )

        # Act
        result = portfolio.rebalance()

        # Assert
        assert [(o.side, o.stock.symbol) for o in result.orders] == [
            (TradeSide.SELL, "AAA"),
            (TradeSide.SELL, "ZZZ"),
            (TradeSide.BUY, "BBB"),
            (TradeSide.BUY, "MMM"),
        ]

    def test_rebalance_is_pure_and_does_not_mutate_holdings(self) -> None:
        # Arrange
        meta = Stock("META", price="100")
        aapl = Stock("AAPL", price="200")
        holdings_input = {meta: 6, aapl: 2}
        allocations_input = {meta: "0.4", aapl: "0.6"}
        portfolio = Portfolio(holdings=holdings_input, allocations=allocations_input)

        # Mutate caller dicts after construction
        holdings_input[meta] = 999
        allocations_input[meta] = "0.9"

        # Act
        first = portfolio.rebalance()
        second = portfolio.rebalance()

        # Assert
        assert first == second
        assert portfolio.holdings == {meta: Decimal("6"), aapl: Decimal("2")}
        assert portfolio.allocations == {meta: Decimal("0.4"), aapl: Decimal("0.6")}


class TestPortfolioValidation:
    @pytest.mark.parametrize("weights", [("0.4", "0.5"), ("0.6", "0.6")])
    def test_rejects_allocations_not_summing_to_one(self, weights: tuple[str, str]) -> None:
        meta = Stock("META", price="100")
        aapl = Stock("AAPL", price="200")
        with pytest.raises(ValueError, match="sum to 1"):
            Portfolio(allocations={meta: weights[0], aapl: weights[1]})

    def test_rejects_negative_allocation_weight(self) -> None:
        meta = Stock("META", price="100")
        aapl = Stock("AAPL", price="200")
        with pytest.raises(ValueError, match="weight"):
            Portfolio(allocations={meta: "-0.2", aapl: "1.2"})

    def test_rejects_negative_holding_shares(self) -> None:
        meta = Stock("META", price="100")
        with pytest.raises(ValueError, match="shares"):
            Portfolio(holdings={meta: -1})

    def test_rejects_rebalance_without_allocations(self) -> None:
        meta = Stock("META", price="100")
        portfolio = Portfolio(holdings={meta: 5})
        with pytest.raises(ValueError, match="allocations"):
            portfolio.rebalance()

    def test_rejects_negative_min_trade_amount(self) -> None:
        meta = Stock("META", price="100")
        portfolio = Portfolio(holdings={meta: 5}, allocations={meta: "1"})
        with pytest.raises(ValueError, match="min_trade_amount"):
            portfolio.rebalance(min_trade_amount="-1")

    def test_rejects_conflicting_stock_instances_for_same_symbol(self) -> None:
        meta_a = Stock("META", price="100")
        meta_b = Stock("META", price="200")
        with pytest.raises(ValueError, match="Duplicate symbol"):
            Portfolio(holdings={meta_a: 5}, allocations={meta_b: "1"})

    def test_raises_when_stock_has_no_price_during_rebalance(self) -> None:
        meta = Stock("META", price="100")
        aapl = Stock("AAPL")  # No price set
        portfolio = Portfolio(
            holdings={meta: 5},
            allocations={meta: "0.4", aapl: "0.6"},
        )
        with pytest.raises(ValueError, match="price"):
            portfolio.rebalance()

    def test_rejects_explicit_empty_allocations_dict(self) -> None:
        meta = Stock("META", price="100")
        with pytest.raises(ValueError, match="sum to 1"):
            Portfolio(holdings={meta: 5}, allocations={})

    def test_rejects_non_stock_key_in_holdings(self) -> None:
        with pytest.raises(TypeError, match="Stock"):
            Portfolio(holdings={"META": 5})  # type: ignore[dict-item]

    def test_normalizes_negative_zero_shares_cleanly(self) -> None:
        meta = Stock("META", price="100")
        aapl = Stock("AAPL", price="100")
        portfolio = Portfolio(
            holdings={meta: "-0", aapl: 10},
            allocations={meta: "0.5", aapl: "0.5"},
        )
        result = portfolio.rebalance()
        assert result.buys[0].current_weight == Decimal("0")
        assert not result.buys[0].current_weight.is_signed()

    def test_total_value_calculates_current_market_value(self) -> None:
        meta = Stock("META", price="100")
        aapl = Stock("AAPL", price="200")
        portfolio = Portfolio(holdings={meta: 3, aapl: 2})
        assert portfolio.total_value() == Decimal("700")
