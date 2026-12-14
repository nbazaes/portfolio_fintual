# Portfolio Rebalancer

A clean Python portfolio management module that computes exact `SELL` and `BUY` orders (with fractional share support and `Decimal` precision) to rebalance a portfolio toward its target stock allocation.

## Quick Example

```python
from decimal import Decimal
from portfolio_rebalancer import Portfolio, Stock

meta = Stock("META", price="100")
aapl = Stock("AAPL", price="200")

# Current holdings: 6 META ($600, 60%) + 2 AAPL ($400, 40%) = $1,000 total
# Target allocation: 40% META ($400), 60% AAPL ($600)
portfolio = Portfolio(
    holdings={meta: 6, aapl: 2},
    allocations={meta: Decimal("0.40"), aapl: Decimal("0.60")},
)

result = portfolio.rebalance()
for order in result.orders:
    print(f"{order.side.value} {order.shares} {order.stock.symbol} (${order.amount})")
# SELL 2 META ($200)
# BUY 1 AAPL ($200)

# Update last available price dynamically
meta.current_price("150")
updated_result = portfolio.rebalance()
```

## Running the GUI Dashboard

Start the local web dashboard (styled after `fintual.cl` with Hallmark tokens and GSAP GPU-composited animations) to interactively test rebalancing and run the live `pytest` suite from your browser:

```bash
.venv/bin/python -m portfolio_rebalancer.dashboard --port 8000
```

Then open `http://127.0.0.1:8000`.

## Running Tests

```bash
uv venv
uv pip install -e ".[dev]"
.venv/bin/pytest --cov=portfolio_rebalancer --cov-report=term-missing -v
```

## Design & Process Documentation

See [PROCESS.md](PROCESS.md) for the full train of thought, design decisions, interactive Q&A, and TDD workflow log.
