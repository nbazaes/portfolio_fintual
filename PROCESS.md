# Portfolio Rebalancer — Design Process & Train of Thought

This document records the reasoning, interactive decisions, architecture, and Test-Driven Development (TDD) process used to build the `portfolio_rebalancer` module.

---

## 1. Problem Statement & Initial Breakdown

The goal was to design and implement a portfolio management module for a personal investments and trading app:

- **Portfolio**: holds a collection of owned `Stock` positions and a target allocation distribution (e.g., `40% META`, `60% AAPL`).
- **Stock**: provides a `current_price` method that receives the last available market price.
- **Rebalance**: a `Portfolio.rebalance()` method that determines which stocks to **sell** and which to **buy** so the portfolio matches its target allocation.

---

## 2. Discovery & User Interactions

### Step 1: Workspace Inspection
The target directory (`/home/nicolas/Desarrollo/portfolio_fintual`) started completely empty—no language runtime, scaffolding, or prior code existed.

### Step 2: Clarifying Requirements
Before drafting an implementation plan, three high-impact design questions were posed to align on constraints and trade-offs:

| # | Question | Decision |
|---|----------|----------|
| 1 | **Programming language** (Python vs. TypeScript vs. Ruby) | **Python** — clean OOP, `decimal.Decimal` precision for financial math, `pytest` suite. |
| 2 | **Share quantities** (Fractional shares vs. Whole shares only) | **Fractional shares** — exact `Decimal` arithmetic with no leftover cash remainder. |
| 3 | **Deliverables** (Core module + tests + process log vs. adding a CLI demo) | **Core module + comprehensive tests + `PROCESS.md`** (focused, no unnecessary scaffolding). |

### Step 3: Implementation Plan & Approval
A detailed technical plan (`implementation_plan.md`) was drafted covering class diagrams, method signatures, validation rules, edge cases, and the verification strategy. Key design choices highlighted for approval:
1. `Stock.current_price(last_price=None)` acting as both setter (when passed a price) and getter (when called with no argument).
2. `Portfolio.rebalance()` being a pure read-only calculation returning immutable `TradeOrder` objects (`SELL` before `BUY`), with an optional `min_trade_amount` threshold.

The user reviewed and explicitly approved the plan before any code was written.

---

## 3. Train of Thought & Architectural Decisions

### Financial Precision (`Decimal` over `float`)
Binary floating-point arithmetic introduces representation drift (e.g., `0.1 + 0.2 = 0.30000000000000004`), which breaks exact allocation sum checks (`sum(weights) == 1`) and monetary comparisons.
- All prices, share counts, weights, and trade amounts are stored as `decimal.Decimal`.
- A centralized `to_decimal()` helper converts `Decimal`, `int`, `str`, and `float` inputs safely (`Decimal(str(value))` for floats) while explicitly rejecting `bool`, `NaN`, `Infinity`, and unparseable values.

### `Stock.current_price` Semantics
The prompt specifies: *"Assume each Stock has a 'Current Price' method that receives the last available price."*
- Rather than coupling `Stock` to an external market-data API, `Stock.current_price(last_price=None)` accepts the latest price when provided (validating `> 0`), updates the stock's stored price, and returns it.
- Calling `stock.current_price()` with no arguments returns the last recorded price (raising a clear `ValueError` if never set).
- Because `Portfolio` references the `Stock` instances directly, updating a stock's price via `stock.current_price(new_price)` is immediately reflected in subsequent `total_value()` and `rebalance()` calls.

### Representing Holdings & Allocations
- `Portfolio` accepts `holdings: Mapping[Stock, NumericInput]` and `allocations: Mapping[Stock, NumericInput]`.
- Mapping `Stock` objects directly in `allocations` solves a subtle domain requirement: when an allocated stock is **not yet held** (`0` shares), the portfolio still has the `Stock` object and can query its `current_price()` to compute how many shares to buy.
- Internally, positions are indexed by normalized uppercase ticker symbol (`stock.symbol`), and the constructor rejects conflicting `Stock` instances sharing the same ticker symbol to prevent ambiguous pricing.
- Defensive copies are taken on input and returned from `.holdings` / `.allocations` properties so external dict mutations cannot corrupt portfolio state.

### Rebalancing Math & Invariants
For a portfolio with total market value $V = \sum_i q_i \cdot p_i$ and target weights $w_i$ ($\sum_i w_i = 1$):

1. For each stock $i$ in $\text{holdings} \cup \text{allocations}$:
   - Current value: $v_i = q_i \cdot p_i$ (with $q_i = 0$ if not held).
   - Target value: $v_i^* = V \cdot w_i$ (with $w_i = 0$ if held but omitted from target allocations).
   - Value delta: $\Delta v_i = v_i^* - v_i$.
2. Decision rule:
   - $\Delta v_i < 0 \implies$ **SELL** $|\Delta v_i| / p_i$ shares (yielding $|\Delta v_i|$).
   - $\Delta v_i > 0 \implies$ **BUY** $\Delta v_i / p_i$ shares (costing $\Delta v_i$).
   - $\Delta v_i = 0$ or $|\Delta v_i| \le \text{min\_trade\_amount} \implies$ **HOLD** (no order emitted).
3. **Self-financing invariant**:
   $$\sum_i \Delta v_i = V \sum_i w_i - \sum_i v_i = V \cdot 1 - V = 0$$
   Therefore, total proceeds from `SELL` orders always equal total cost of `BUY` orders.
4. **Execution ordering**: `SELL` orders are emitted before `BUY` orders (sorted alphabetically by ticker within each side), matching real trading workflows where overweight positions are liquidated before funding purchases.

### Edge Cases Addressed
- **Empty / zero-value portfolio** ($V = 0$): returns empty `orders` without dividing by zero.
- **Already balanced portfolio**: returns empty `orders`.
- **Allocated stock with 0 shares held**: generates a `BUY` order with `current_weight = 0`.
- **Held stock omitted from target allocation**: generates a full `SELL` order for all held shares (`target_weight = 0`).
- **Dust trades**: optional `min_trade_amount` skips orders whose dollar amount is at or below the threshold.
- **Invalid inputs**: rejects empty symbols, non-positive/non-finite prices, negative shares, weights outside `[0, 1]`, allocations not summing to `1`, rebalancing without allocations, and unset stock prices.

---

## 4. Implementation Process (TDD)

1. **Project Scaffolding**: Created `pyproject.toml` (`src/` layout, `pytest`, `pytest-cov`) and `.gitignore`.
2. **TDD Red Phase**: Wrote `tests/test_stock.py` and `tests/test_portfolio.py` (38 test cases) covering happy paths, invariants, dynamic price updates, and validation boundaries. Verified tests failed on collection (`ImportError`) before implementation.
3. **TDD Green Phase**: Implemented:
   - `src/portfolio_rebalancer/types.py` — `to_decimal`, `TradeSide`, frozen `TradeOrder`, frozen `RebalanceResult`.
   - `src/portfolio_rebalancer/stock.py` — `Stock` class.
   - `src/portfolio_rebalancer/portfolio.py` — `Portfolio` class.
   - `src/portfolio_rebalancer/__init__.py` — public package exports.
4. **Refinement & Code Review**:
   - The first test run passed 37/38 tests at 99% coverage.
   - The single failure exposed an interesting `Decimal` precision subtlety in the test arrangement itself: initializing holdings with `Decimal("100") / Decimal("3")` at price `3` produced `99.99999999999999999999999999` instead of `100` due to 28-digit truncation before multiplication. Updating the test to start from an exact `$100` position (`100` shares at `$1`) buying a `$3` stock cleanly tested repeating fractional shares (`50 / 3`).
   - A dedicated Python code review flagged no critical or high issues and surfaced five valuable hardening improvements that were applied:
     1. Snapshot prices once at the start of `rebalance()` to prevent duplicate `current_price()` calls and ensure consistent pricing across all stocks.
     2. Reject an explicit empty `allocations={}` dict at construction time rather than waiting until `rebalance()`.
     3. Normalize `-0` to `Decimal("0")` and restrict `to_decimal()` to actual numeric/string types.
     4. Validate `str` symbols and `Stock` keys explicitly at public constructor boundaries (`TypeError`).
     5. Document that setting `min_trade_amount > 0` may cause slight differences between total BUY and SELL amounts when dust orders are filtered out.
   - Expanded tests to **44/44 passing with 100% statement coverage**.

---

## 5. Verification Summary

```bash
.venv/bin/pytest --cov=portfolio_rebalancer --cov-report=term-missing -v
```

- **Core module**: 44 unit tests, 100% statement coverage across `__init__.py`, `types.py`, `stock.py`, and `portfolio.py`.
- **GUI Dashboard**:
  - Built a dependency-free Python `ThreadingHTTPServer` (`dashboard.py`) serving live `/api/rebalance`, `/api/presets`, and `/api/tests/run` endpoints backed directly by `Portfolio`, `Stock`, and `pytest`.
  - Designed the interface using Hallmark (`--scope app --genre modern-minimal`), sampling exact Fintual palette hex values (`#005AD5`, `#F0F3FA`, `#E1E8F2`, `#63A4FF`) directly from the user-provided `fintual.cl` screenshot into OKLCH tokens (`.hallmark/brand-spec.md`).
  - Applied `iart-ai/web-animation-skills` GPU-composited motion patterns (GSAP 3 `transform: scaleX(...)` allocation bars, `opacity`/`translateY` row entrances, and full `prefers-reduced-motion: reduce` fallback).
  - Verified with `sloplint.mjs --scope app --genre modern-minimal`: **0 FAIL, 0 REFLEX, 0 WARN**.
