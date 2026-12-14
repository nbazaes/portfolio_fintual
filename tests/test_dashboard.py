from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request

import pytest

from portfolio_rebalancer.dashboard import compute_rebalance_payload, create_server


class TestDashboardPayload:
    def test_computes_classic_40_60_rebalance_payload(self) -> None:
        # Arrange
        payload = {
            "min_trade_amount": "0",
            "stocks": [
                {"symbol": "META", "price": "100", "shares": "6", "allocation": "0.40"},
                {"symbol": "AAPL", "price": "200", "shares": "2", "allocation": "0.60"},
            ],
        }

        # Act
        result = compute_rebalance_payload(payload)

        # Assert
        assert result["total_value"] == "1000"
        assert result["summary"]["balanced"] is False
        assert result["summary"]["total_sell_amount"] == "200"
        assert result["summary"]["total_buy_amount"] == "200"
        assert result["orders"][0]["side"] == "SELL"
        assert result["orders"][0]["symbol"] == "META"
        assert result["orders"][0]["shares"] == "2"
        assert result["orders"][1]["side"] == "BUY"
        assert result["orders"][1]["symbol"] == "AAPL"
        assert result["orders"][1]["shares"] == "1"

    def test_rejects_empty_stocks_list(self) -> None:
        with pytest.raises(ValueError, match="at least one stock"):
            compute_rebalance_payload({"stocks": []})


class TestDashboardHTTPServer:
    @pytest.fixture()
    def server_url(self):
        server = create_server("127.0.0.1", 0)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{port}"
        finally:
            server.shutdown()
            server.server_close()

    def test_serves_index_html_and_presets(self, server_url: str) -> None:
        with urllib.request.urlopen(f"{server_url}/") as resp:
            assert resp.status == 200
            html = resp.read().decode("utf-8")
            assert '<html lang="es">' in html
            assert "Balanceador de Portafolio" in html

        with urllib.request.urlopen(f"{server_url}/api/presets") as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert len(data["presets"]) == 4

    def test_rebalance_endpoint_returns_orders_and_validates_errors(self, server_url: str) -> None:
        req = urllib.request.Request(
            f"{server_url}/api/rebalance",
            data=json.dumps(
                {
                    "min_trade_amount": "0",
                    "stocks": [
                        {"symbol": "META", "price": "100", "shares": "6", "allocation": "0.40"},
                        {"symbol": "AAPL", "price": "200", "shares": "2", "allocation": "0.60"},
                    ],
                }
            ).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 200
            body = json.loads(resp.read().decode("utf-8"))
            assert body["total_value"] == "1000"

        bad_req = urllib.request.Request(
            f"{server_url}/api/rebalance",
            data=json.dumps(
                {
                    "stocks": [
                        {"symbol": "META", "price": "100", "shares": "6", "allocation": "0.30"},
                    ]
                }
            ).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with pytest.raises(urllib.error.HTTPError) as exc_info:
            urllib.request.urlopen(bad_req)
        assert exc_info.value.code == 400

    def test_blocks_static_path_traversal(self, server_url: str) -> None:
        with pytest.raises(urllib.error.HTTPError) as exc_info:
            urllib.request.urlopen(f"{server_url}/../dashboard.py")
        assert exc_info.value.code == 404
