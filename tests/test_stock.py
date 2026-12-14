from decimal import Decimal

import pytest

from portfolio_rebalancer import Stock


class TestStock:
    def test_normalizes_symbol_to_uppercase_and_strips_whitespace(self) -> None:
        # Arrange & Act
        stock = Stock("  aapl ", price="180.50")

        # Assert
        assert stock.symbol == "AAPL"
        assert stock.current_price() == Decimal("180.50")

    @pytest.mark.parametrize("bad_symbol", ["", "   ", "\t\n"])
    def test_raises_error_for_empty_symbol(self, bad_symbol: str) -> None:
        with pytest.raises(ValueError, match="symbol"):
            Stock(bad_symbol)

    def test_raises_type_error_for_non_string_symbol(self) -> None:
        with pytest.raises(TypeError, match="symbol"):
            Stock(123)  # type: ignore[arg-type]

    def test_current_price_raises_when_price_never_set(self) -> None:
        # Arrange
        stock = Stock("META")

        # Act & Assert
        with pytest.raises(ValueError, match="price"):
            stock.current_price()

    def test_current_price_sets_and_updates_last_available_price(self) -> None:
        # Arrange
        stock = Stock("META")

        # Act
        first = stock.current_price(Decimal("500.25"))
        second = stock.current_price("525.75")

        # Assert
        assert first == Decimal("500.25")
        assert second == Decimal("525.75")
        assert stock.current_price() == Decimal("525.75")

    @pytest.mark.parametrize(
        ("raw_price", "expected"),
        [
            (100, Decimal("100")),
            ("123.45", Decimal("123.45")),
            (0.1, Decimal("0.1")),
            (Decimal("99.99"), Decimal("99.99")),
        ],
    )
    def test_accepts_numeric_types_without_float_drift(
        self, raw_price: Decimal | int | str | float, expected: Decimal
    ) -> None:
        stock = Stock("AAPL", price=raw_price)
        assert stock.current_price() == expected

    @pytest.mark.parametrize(
        "invalid_price",
        [0, -1, "-0.01", "not-a-number", Decimal("0"), Decimal("NaN"), Decimal("Infinity"), float("inf"), True, False],
    )
    def test_rejects_non_positive_or_non_finite_prices(self, invalid_price: object) -> None:
        stock = Stock("AAPL")
        with pytest.raises(ValueError):
            stock.current_price(invalid_price)  # type: ignore[arg-type]

    def test_repr_includes_symbol_and_price(self) -> None:
        unset = Stock("META")
        priced = Stock("META", price="500")

        assert "META" in repr(unset)
        assert "500" in repr(priced)
