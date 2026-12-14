# Balanceador de Portafolio: Proceso de Diseño e Hilo de Pensamiento

Este documento registra el razonamiento, las interacciones y decisiones tomadas junto al usuario, la arquitectura del módulo `portfolio_rebalancer`, el flujo de desarrollo guiado por pruebas (TDD) y la construcción del panel web interactivo.

---

## 1. Planteamiento del problema y análisis inicial

El objetivo fue diseñar e implementar un módulo de gestión de portafolios para una aplicación de inversiones personales y trading:

- **Portfolio**: mantiene una colección de acciones (`Stock`) actualmente en cartera y una distribución objetivo (*allocated stocks*, por ejemplo: `40% META`, `60% AAPL`).
- **Stock**: expone un método `current_price` que recibe el último precio disponible de la acción.
- **Rebalanceo**: un método `Portfolio.rebalance()` que indica qué acciones deben **venderse** y cuáles deben **comprarse** para llevar el portafolio a su distribución objetivo.

---

## 2. Exploración e interacciones con el usuario

### Paso 1: Inspección del espacio de trabajo
El directorio del proyecto (`/home/nicolas/Desarrollo/portfolio_fintual`) comenzó completamente vacío, sin lenguaje predefinido ni configuración previa.

### Paso 2: Preguntas de alineamiento
Antes de redactar el plan de implementación, se plantearon tres preguntas clave para definir alcance y restricciones:

| # | Pregunta | Decisión acordada |
|---|----------|-------------------|
| 1 | **Lenguaje de programación** (Python vs. TypeScript vs. Ruby) | **Python**: orientación a objetos limpia, precisión financiera con `decimal.Decimal` y suite `pytest`. |
| 2 | **Cantidad de acciones** (Acciones fraccionarias vs. solo acciones enteras) | **Acciones fraccionarias**: aritmética exacta con `Decimal`, sin caja remanente por redondeo. |
| 3 | **Entregables** (Módulo base + pruebas + registro de proceso vs. CLI adicional) | **Módulo base + suite completa de pruebas + `PROCESS.md`**. |

### Paso 3: Planificación y aprobación
Se elaboró un plan técnico detallado (`implementation_plan.md`) con diagrama de clases, firmas de métodos, reglas de validación, casos borde y estrategia de verificación. Se destacaron dos decisiones clave para validación antes de escribir código:
1. `Stock.current_price(last_price=None)` funcionando como actualizador (al recibir un precio) y lector (al llamarse sin argumentos).
2. `Portfolio.rebalance()` como operación pura de solo lectura que devuelve objetos inmutables `TradeOrder` (órdenes `SELL` antes que `BUY`), con parámetro opcional `min_trade_amount`.

El usuario aprobó el plan explícitamente antes de iniciar la implementación.

---

## 3. Hilo de pensamiento y decisiones de arquitectura

### Precisión financiera (`Decimal` sobre `float`)
La aritmética de punto flotante binario introduce errores de representación (por ejemplo, `0.1 + 0.2 = 0.30000000000000004`), lo que rompe validaciones exactas como `sum(weights) == 1` y comparaciones monetarias.
- Todos los precios, cantidades de acciones, ponderaciones y montos se representan con `decimal.Decimal`.
- Un helper centralizado `to_decimal()` convierte entradas `Decimal`, `int`, `str` y `float` de forma segura (`Decimal(str(value))` para flotantes), normaliza `-0` a `0` y rechaza `bool`, `NaN`, `Infinity`, tipos arbitrarios y textos no numéricos.

### Semántica de `Stock.current_price`
El enunciado indica: *"Assume each Stock has a 'Current Price' method that receives the last available price."*
- En lugar de acoplar `Stock` a una API externa de datos de mercado, `Stock.current_price(last_price=None)` recibe el último precio disponible, valida que sea estrictamente positivo (`> 0`), lo almacena y lo retorna.
- Al invocar `stock.current_price()` sin argumentos, devuelve el último precio registrado (o lanza `ValueError` si nunca se estableció).
- Como `Portfolio` referencia directamente las instancias de `Stock`, actualizar un precio con `stock.current_price(nuevo_precio)` se refleja de inmediato en `total_value()` y `rebalance()`.

### Modelado de posiciones y distribución objetivo
- `Portfolio` recibe `holdings: Mapping[Stock, NumericInput]` y `allocations: Mapping[Stock, NumericInput]`.
- Mapear instancias de `Stock` directamente en `allocations` resuelve un caso fundamental: cuando una acción asignada **todavía no se posee** (`0` acciones), el portafolio igualmente dispone del objeto `Stock` y de su `current_price()` para calcular cuántas acciones comprar.
- Internamente se indexa por nemotécnico normalizado en mayúsculas (`stock.symbol`) y se rechazan instancias distintas de `Stock` con el mismo símbolo para evitar precios ambiguos.
- Se realizan copias defensivas al construir el portafolio y al exponer `.holdings` y `.allocations`, evitando mutaciones externas accidentales.

### Matemática del rebalanceo e invariantes
Para un portafolio con valor total de mercado $V = \sum_i q_i \cdot p_i$ y ponderaciones objetivo $w_i$ ($\sum_i w_i = 1$):

1. Para cada acción $i$ en $\text{holdings} \cup \text{allocations}$:
   - Valor actual: $v_i = q_i \cdot p_i$ (con $q_i = 0$ si no está en cartera).
   - Valor objetivo: $v_i^* = V \cdot w_i$ (con $w_i = 0$ si está en cartera pero fuera del objetivo).
   - Diferencia de valor: $\Delta v_i = v_i^* - v_i$.
2. Regla de decisión:
   - $\Delta v_i < 0 \implies$ **SELL** $|\Delta v_i| / p_i$ acciones (monto $|\Delta v_i|$).
   - $\Delta v_i > 0 \implies$ **BUY** $\Delta v_i / p_i$ acciones (monto $\Delta v_i$).
   - $\Delta v_i = 0$ o $|\Delta v_i| \le \text{min\_trade\_amount} \implies$ **Sin orden** (se omite).
3. **Invariante de autofinanciamiento**:
   $$\sum_i \Delta v_i = V \sum_i w_i - \sum_i v_i = V \cdot 1 - V = 0$$
   En ausencia de umbral de filtrado (`min_trade_amount = 0`), el total vendido equivale exactamente al total comprado.
4. **Orden de ejecución**: se emiten primero las órdenes `SELL` y luego las `BUY` (ordenadas alfabéticamente por nemotécnico en cada grupo), reflejando el flujo real donde primero se liquidan posiciones sobreponderadas para financiar las compras.

### Casos borde contemplados
- **Portafolio vacío o con valor cero** ($V = 0$): retorna una lista vacía de órdenes sin división por cero.
- **Portafolio ya balanceado**: retorna lista vacía de órdenes.
- **Acción en objetivo con 0 acciones en cartera**: genera orden `BUY` con `current_weight = 0`.
- **Acción en cartera fuera del objetivo**: genera orden `SELL` por el total de acciones (`target_weight = 0`).
- **Órdenes mínimas (*dust trades*)**: parámetro opcional `min_trade_amount` para omitir ajustes irrelevantes.
- **Validaciones en fronteras**: rechaza símbolos vacíos o no `str`, precios no positivos o no finitos, acciones negativas, ponderaciones fuera de `[0, 1]`, asignaciones que no suman `1` (incluido `{}` vacío), claves que no son instancias de `Stock`, símbolos duplicados con distintas instancias y precios faltantes.

---

## 4. Proceso de implementación (TDD) y revisión de código

1. **Estructura inicial**: se creó `pyproject.toml` con layout `src/`, configuración de `pytest` / `pytest-cov` y `.gitignore`.
2. **Fase Roja (TDD Red)**: se escribieron primero `tests/test_stock.py` y `tests/test_portfolio.py` (38 pruebas) verificando su fallo esperado (`ImportError`) antes de implementar el código.
3. **Fase Verde (TDD Green)**: se implementaron `types.py`, `stock.py`, `portfolio.py` y `__init__.py`.
4. **Refinamiento y revisión de código**:
   - En la primera corrida aprobaron 37/38 pruebas (99% de cobertura). La única falla detectó un detalle interesante en la preparación de la prueba de decimales periódicos (`Decimal("100") / Decimal("3") * Decimal("3")` truncaba a 28 dígitos en `99.9999...`); se ajustó la prueba para partir de una posición exacta de `$100` comprando una acción de `$3` (`50 / 3` acciones).
   - Se ejecutó una revisión de código Python dedicada (sin hallazgos críticos ni altos) que aportó cinco mejoras de robustez:
     1. Tomar una instantánea única de precios al inicio de `rebalance()` para evitar llamadas repetidas a `current_price()`.
     2. Rechazar `allocations={}` explícito en el constructor en lugar de diferirlo a `rebalance()`.
     3. Normalizar `-0` a `Decimal("0")` y restringir `to_decimal()` a tipos numéricos/cadena reales.
     4. Validar `str` y `Stock` explícitamente en los constructores (`TypeError`).
     5. Documentar que `min_trade_amount > 0` puede producir diferencias menores entre montos de compra y venta al omitir órdenes pequeñas.
   - El núcleo alcanzó **44/44 pruebas aprobadas con 100% de cobertura de sentencias**.

---

## 5. Panel web interactivo (Hallmark + diseño Fintual + animaciones)

Posteriormente, el usuario solicitó un panel gráfico para mostrar el funcionamiento del balanceador y los resultados de las pruebas, aplicando el skill **Hallmark**, tomando como referencia visual una captura de `fintual.cl`, utilizando los patrones de animación de `iart-ai/web-animation-skills` y configurándolo en **español por defecto**:

- **Servidor backend (`dashboard.py`)**: implementado con `ThreadingHTTPServer` de la biblioteca estándar de Python (cero dependencias externas). Expone `/api/rebalance`, `/api/presets` y `/api/tests/run` conectados directamente al módulo Python y a `pytest`, con protección contra *path traversal* en archivos estáticos.
- **Sistema visual Hallmark + marca Fintual**: se extrajeron los colores hexadecimales reales directamente desde la captura de `fintual.cl` con ImageMagick (`#005AD5`, `#63A4FF`, `#F0F3FA`, `#E1E8F2`, `#FFFFFF`) y se convirtieron a tokens OKLCH en `tokens.css` y `.hallmark/brand-spec.md`.
- **Animaciones (`web-animation-skills`)**: animaciones aceleradas por GPU usando exclusivamente `transform` (`scaleX` en las barras de distribución actual vs. objetivo y `translateY`) y `opacity` con GSAP 3 y respaldo completo para `prefers-reduced-motion: reduce`.
- **Idioma por defecto en español**: interfaz completa en español (`<html lang="es">`) con selector integrado `Español / English` en la barra superior.
- **Auditoría Hallmark (`sloplint.mjs --scope app --genre modern-minimal`)**: **0 FAIL, 0 REFLEX, 0 WARN**.

---

## 6. Resumen de verificación

```bash
.venv/bin/pytest --cov=portfolio_rebalancer --cov-report=term-missing -v
```

- **Pruebas totales**: **49 aprobadas**, 0 fallidas (`test_stock.py`, `test_portfolio.py`, `test_dashboard.py`).
- **Cobertura**: **100%** en todos los módulos del núcleo (`__init__.py`, `types.py`, `stock.py`, `portfolio.py`) y **85%** total incluyendo el servidor HTTP.
- **Repositorio publicado**: `https://github.com/nbazaes/portfolio_fintual` (rama `main`).
