# Balanceador de Portafolio (`portfolio-rebalancer`)

Módulo de gestión de portafolios en Python que calcula órdenes exactas de **venta (`SELL`)** y **compra (`BUY`)** —con soporte para acciones fraccionarias y aritmética exacta mediante `decimal.Decimal`— para rebalancear un portafolio hacia su distribución objetivo.

Incluye además un panel web interactivo en español (con soporte para inglés) inspirado en el diseño de `fintual.cl` para probar escenarios de rebalanceo y ejecutar la suite `pytest` en vivo.

## Ejemplo rápido

```python
from decimal import Decimal
from portfolio_rebalancer import Portfolio, Stock

meta = Stock("META", price="100")
aapl = Stock("AAPL", price="200")

# Posición actual: 6 META ($600, 60%) + 2 AAPL ($400, 40%) = $1,000 total
# Distribución objetivo: 40% META ($400), 60% AAPL ($600)
portfolio = Portfolio(
    holdings={meta: 6, aapl: 2},
    allocations={meta: Decimal("0.40"), aapl: Decimal("0.60")},
)

result = portfolio.rebalance()
for order in result.orders:
    print(f"{order.side.value} {order.shares} {order.stock.symbol} (${order.amount})")
# SELL 2 META ($200)
# BUY 1 AAPL ($200)

# Actualizar el último precio disponible dinámicamente
meta.current_price("150")
updated_result = portfolio.rebalance()
```

## Ejecutar el panel web (GUI)

Inicia el servidor local para interactuar con el balanceador y ejecutar las pruebas unitarias desde el navegador (en español por defecto, con selector `Español / English`):

```bash
.venv/bin/python -m portfolio_rebalancer.dashboard --port 8000
```

Luego abre `http://127.0.0.1:8000`.

## Ejecutar las pruebas

```bash
uv venv
uv pip install -e ".[dev]"
.venv/bin/pytest --cov=portfolio_rebalancer --cov-report=term-missing -v
```

## Documentación del proceso y decisiones de diseño

- Consulta [PROCESS.md](PROCESS.md) para revisar el hilo de pensamiento completo, las interacciones, el sustento matemático, el flujo TDD y el detalle de verificación.
- Consulta [CONVERSATION.md](CONVERSATION.md) para leer la transcripción completa de la conversación en Antigravity.
