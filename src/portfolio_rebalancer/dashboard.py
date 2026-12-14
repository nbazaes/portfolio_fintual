from __future__ import annotations

import argparse
import json
import mimetypes
import re
import subprocess
import sys
from decimal import Decimal
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from portfolio_rebalancer.portfolio import Portfolio
from portfolio_rebalancer.stock import Stock
from portfolio_rebalancer.types import ZERO

STATIC_DIR = Path(__file__).resolve().parent / "dashboard_static"
PROJECT_ROOT = Path(__file__).resolve().parents[2]
MAX_BODY_BYTES = 65_536

PRESETS: list[dict[str, Any]] = [
    {
        "id": "classic-40-60",
        "name": "META 40% / AAPL 60%",
        "description": "META sobreponderada ($600) y AAPL subponderada ($400) en un portafolio de $1,000.",
        "min_trade_amount": "0",
        "stocks": [
            {"symbol": "META", "price": "100", "shares": "6", "allocation": "0.40"},
            {"symbol": "AAPL", "price": "200", "shares": "2", "allocation": "0.60"},
        ],
    },
    {
        "id": "price-surge",
        "name": "Alza de precio (META 2x)",
        "description": "Portafolio balanceado luego de que META duplica su precio de $100 a $200 por acción.",
        "min_trade_amount": "0",
        "stocks": [
            {"symbol": "META", "price": "200", "shares": "4", "allocation": "0.40"},
            {"symbol": "AAPL", "price": "200", "shares": "3", "allocation": "0.60"},
        ],
    },
    {
        "id": "exit-unallocated",
        "name": "Salir de GOOG sin asignación",
        "description": "Liquida una posición en GOOG fuera del objetivo y asigna el saldo a META y AAPL.",
        "min_trade_amount": "0",
        "stocks": [
            {"symbol": "META", "price": "100", "shares": "5", "allocation": "0.40"},
            {"symbol": "AAPL", "price": "200", "shares": "0", "allocation": "0.60"},
            {"symbol": "GOOG", "price": "250", "shares": "2", "allocation": "0"},
        ],
    },
    {
        "id": "fractional-thirds",
        "name": "Fracciones periódicas exactas",
        "description": "División exacta con Decimal al comprar una acción de $3 con $50 disponibles.",
        "min_trade_amount": "0",
        "stocks": [
            {"symbol": "META", "price": "1", "shares": "100", "allocation": "0.50"},
            {"symbol": "AAPL", "price": "3", "shares": "0", "allocation": "0.50"},
        ],
    },
]

TEST_LINE_RE = re.compile(
    r"^(tests/[^\s:]+)::(?:([^\s:]+)::)?(.+?)\s+(PASSED|FAILED|SKIPPED|ERROR)\b"
)
COV_LINE_RE = re.compile(
    r"^(src/portfolio_rebalancer/[^\s]+|TOTAL)\s+(\d+)\s+(\d+)\s+(\d+%)"
)
SUMMARY_TIME_RE = re.compile(r"in\s+([0-9.]+)s")


def _fmt_decimal(value: Decimal, places: int = 6) -> str:
    quant = Decimal("1").scaleb(-places)
    rounded = value.quantize(quant)
    text = format(rounded.normalize(), "f")
    return "0" if text in ("-0", "-0.0") else text


def compute_rebalance_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """Run the real Portfolio.rebalance() logic from a JSON-serializable payload."""
    raw_stocks = payload.get("stocks")
    if not isinstance(raw_stocks, list) or not raw_stocks:
        raise ValueError("Provide at least one stock row to rebalance")

    holdings: dict[Stock, str] = {}
    allocations: dict[Stock, str] = {}
    stock_objs: list[Stock] = []

    for row in raw_stocks:
        if not isinstance(row, dict):
            raise ValueError("Each stock entry must be an object")
        symbol = row.get("symbol", "")
        price = row.get("price")
        shares = row.get("shares", "0")
        alloc = row.get("allocation", "0")

        stock = Stock(symbol, price=price)
        stock_objs.append(stock)
        holdings[stock] = str(shares)
        alloc_str = str(alloc).strip()
        if alloc_str != "" and Decimal(alloc_str) != ZERO:
            allocations[stock] = alloc_str

    min_trade_amount = str(payload.get("min_trade_amount", "0"))
    portfolio = Portfolio(holdings=holdings, allocations=allocations)
    result = portfolio.rebalance(min_trade_amount=min_trade_amount)

    total = result.total_value
    positions: list[dict[str, str]] = []
    for stock in stock_objs:
        qty = portfolio.holdings.get(stock, ZERO)
        price_val = stock.current_price()
        cur_val = qty * price_val
        cur_w = (cur_val / total) if total > ZERO else ZERO
        tgt_w = portfolio.allocations.get(stock, ZERO)
        tgt_val = total * tgt_w
        positions.append(
            {
                "symbol": stock.symbol,
                "price": _fmt_decimal(price_val, 4),
                "shares": _fmt_decimal(qty, 6),
                "current_value": _fmt_decimal(cur_val, 2),
                "current_weight": _fmt_decimal(cur_w, 6),
                "target_weight": _fmt_decimal(tgt_w, 6),
                "target_value": _fmt_decimal(tgt_val, 2),
                "delta_value": _fmt_decimal(tgt_val - cur_val, 2),
            }
        )

    orders = [
        {
            "symbol": order.stock.symbol,
            "side": order.side.value,
            "shares": _fmt_decimal(order.shares, 6),
            "amount": _fmt_decimal(order.amount, 2),
            "current_weight": _fmt_decimal(order.current_weight, 6),
            "target_weight": _fmt_decimal(order.target_weight, 6),
        }
        for order in result.orders
    ]

    total_sells = sum((o.amount for o in result.sells), ZERO)
    total_buys = sum((o.amount for o in result.buys), ZERO)

    return {
        "total_value": _fmt_decimal(total, 2),
        "positions": positions,
        "orders": orders,
        "summary": {
            "total_sell_amount": _fmt_decimal(total_sells, 2),
            "total_buy_amount": _fmt_decimal(total_buys, 2),
            "sell_count": len(result.sells),
            "buy_count": len(result.buys),
            "balanced": len(result.orders) == 0,
        },
    }


def run_pytest_suite() -> dict[str, Any]:
    """Execute the real pytest suite with coverage and parse structured results."""
    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "--cov=portfolio_rebalancer",
        "--cov-report=term-missing",
        "-v",
    ]
    proc = subprocess.run(
        cmd,
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    output = proc.stdout + ("\n" + proc.stderr if proc.stderr else "")

    tests: list[dict[str, str]] = []
    coverage: list[dict[str, str | int]] = []
    duration_seconds = "0.00"

    for line in output.splitlines():
        test_match = TEST_LINE_RE.match(line.strip())
        if test_match:
            file_path, cls_name, test_name, outcome = test_match.groups()
            tests.append(
                {
                    "file": file_path,
                    "group": cls_name or "module",
                    "name": test_name,
                    "outcome": outcome,
                }
            )
            continue

        cov_match = COV_LINE_RE.match(line.strip())
        if cov_match:
            module_path, stmts, missed, pct = cov_match.groups()
            coverage.append(
                {
                    "module": module_path,
                    "statements": int(stmts),
                    "missed": int(missed),
                    "cover": pct,
                }
            )
            continue

        if "passed" in line or "failed" in line:
            time_match = SUMMARY_TIME_RE.search(line)
            if time_match:
                duration_seconds = time_match.group(1)

    passed = sum(1 for t in tests if t["outcome"] == "PASSED")
    failed = sum(1 for t in tests if t["outcome"] != "PASSED")
    total_cov = next((c["cover"] for c in coverage if c["module"] == "TOTAL"), "0%")

    return {
        "ok": proc.returncode == 0,
        "exit_code": proc.returncode,
        "passed": passed,
        "failed": failed,
        "total": len(tests),
        "duration_seconds": duration_seconds,
        "total_coverage": total_cov,
        "tests": tests,
        "coverage": coverage,
    }


class DashboardHandler(BaseHTTPRequestHandler):
    """HTTP handler serving the Hallmark dashboard UI and live Python APIs."""

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return

    def _send_json(self, status: HTTPStatus, body: dict[str, Any] | list[Any]) -> None:
        encoded = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(encoded)

    def _read_json_body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length > MAX_BODY_BYTES:
            raise ValueError("Request payload too large")
        raw = self.rfile.read(length) if length > 0 else b"{}"
        parsed = json.loads(raw.decode("utf-8"))
        if not isinstance(parsed, dict):
            raise ValueError("JSON body must be an object")
        return parsed

    def _serve_static(self, rel_path: str) -> None:
        target = (STATIC_DIR / rel_path.lstrip("/")).resolve()
        if not target.is_relative_to(STATIC_DIR) or not target.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")
            return

        content_type, _ = mimetypes.guess_type(str(target))
        data = target.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            self._serve_static("index.html")
            return
        if path == "/api/presets":
            self._send_json(HTTPStatus.OK, {"presets": PRESETS})
            return
        self._serve_static(path)

    def do_POST(self) -> None:
        path = self.path.split("?", 1)[0]
        if path == "/api/rebalance":
            try:
                body = self._read_json_body()
                result = compute_rebalance_payload(body)
            except (ValueError, TypeError, json.JSONDecodeError) as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return
            self._send_json(HTTPStatus.OK, result)
            return

        if path == "/api/tests/run":
            try:
                result = run_pytest_suite()
            except subprocess.TimeoutExpired:
                self._send_json(HTTPStatus.GATEWAY_TIMEOUT, {"error": "Test suite timed out"})
                return
            self._send_json(HTTPStatus.OK, result)
            return

        self._send_json(HTTPStatus.NOT_FOUND, {"error": f"Unknown endpoint: {path}"})


def create_server(host: str = "127.0.0.1", port: int = 8000) -> ThreadingHTTPServer:
    """Create a configured ThreadingHTTPServer instance."""
    return ThreadingHTTPServer((host, port), DashboardHandler)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Portfolio Rebalancer GUI dashboard.")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="Bind port (default: 8000)")
    args = parser.parse_args()

    server = create_server(args.host, args.port)
    print(f"Portfolio Rebalancer dashboard running at http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
