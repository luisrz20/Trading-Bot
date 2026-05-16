# 🤖 Trading Bot — Paper Trading Automatizado

> Bot de paper trading para renta variable estadounidense con análisis técnico, sentimiento de noticias vía IA, y dashboard en tiempo real.

---

## 📋 Índice

- [¿Qué hace este proyecto?](#qué-hace-este-proyecto)
- [Arquitectura](#arquitectura)
- [Stack tecnológico](#stack-tecnológico)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Requisitos previos](#requisitos-previos)
- [Instalación y puesta en marcha](#instalación-y-puesta-en-marcha)
- [Variables de entorno](#variables-de-entorno)
- [Cómo funciona el bot](#cómo-funciona-el-bot)
- [Dashboard](#dashboard)
- [Seguridad](#seguridad)
- [Tests](#tests)
- [Límites y costes](#límites-y-costes)
- [Roadmap](#roadmap)

---

## ¿Qué hace este proyecto?

Sistema de **paper trading automatizado** (dinero ficticio) para 5 acciones del NYSE:

`AAPL` · `MSFT` · `GOOGL` · `AMZN` · `NVDA`

El bot combina dos señales para decidir si comprar, vender o mantener:

| Señal | Peso | Fuente |
|---|---|---|
| Análisis técnico (RSI, SMA, MACD) | 60% | `yfinance` + `pandas-ta` |
| Sentimiento de noticias (IA) | 40% | `NewsAPI` + `Claude Haiku` |

Opera durante horario NYSE (9:30–16:00 ET) en ciclos de 30 minutos.  
Un dashboard React muestra el P&L, historial de trades y estado del bot en tiempo real.

---

## Arquitectura

```
┌─────────────────────────────────────────────────────┐
│                    FRONTEND (React)                  │
│  Dashboard · PnLChart · TradeTable · BotStatusBar   │
│              WebSocket + REST polling                │
└──────────────────────┬──────────────────────────────┘
                       │ HTTP / WebSocket
┌──────────────────────▼──────────────────────────────┐
│                   BACKEND (FastAPI)                  │
│                                                      │
│  ┌─────────────┐  ┌──────────────┐  ┌────────────┐  │
│  │  APScheduler│  │ Bot Engine   │  │  REST API  │  │
│  │  (30 min)   │→ │  Strategy    │  │  /portfolio│  │
│  └─────────────┘  │  Executor    │  │  /trades   │  │
│                   └──────┬───────┘  │  /config   │  │
│                          │          └────────────┘  │
│  ┌───────────────────────▼─────────────────────────┐│
│  │              Servicios externos                  ││
│  │  yfinance (market data) · NewsAPI · Claude Haiku ││
│  └───────────────────────┬─────────────────────────┘│
│                          │                           │
│  ┌───────────────────────▼─────────────────────────┐│
│  │              SQLite (SQLAlchemy)                 ││
│  │  Portfolio · Trades · NewsCache · ApiUsage       ││
│  └─────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────┘
```

---

## Stack tecnológico

### Backend
| Tecnología | Uso |
|---|---|
| Python 3.11+ | Lenguaje principal |
| FastAPI | API REST + WebSocket |
| APScheduler | Ciclos automáticos del bot |
| SQLAlchemy + SQLite | Persistencia local |
| pandas-ta | Indicadores técnicos (RSI, SMA, MACD) |
| yfinance | Datos de mercado gratuitos |
| PyJWT | Autenticación JWT |
| NewsAPI | Headlines de noticias |
| Anthropic Claude Haiku | Análisis de sentimiento |

### Frontend
| Tecnología | Uso |
|---|---|
| React 18 + TypeScript | UI |
| Vite | Bundler |
| Tailwind CSS | Estilos |
| Recharts | Gráfico P&L |
| WebSocket nativo | Feed en tiempo real |

---

## Estructura del proyecto

```
trading-bot/
├── backend/
│   ├── app/
│   │   ├── api/endpoints/       # portfolio, trades, config, ws
│   │   ├── core/                # config, logging, security
│   │   ├── db/                  # engine SQLAlchemy
│   │   ├── models/              # Portfolio, Trade, NewsCache, ApiUsage
│   │   ├── schemas/             # Pydantic schemas
│   │   ├── services/
│   │   │   ├── ai/              # news_analyzer.py (Claude Haiku)
│   │   │   ├── bot/             # engine, executor, strategy
│   │   │   └── data/            # market.py (yfinance)
│   │   └── main.py              # FastAPI app
│   ├── tests/
│   │   ├── unit/                # test_schemas, test_strategy
│   │   └── integration/         # test_endpoints, test_security
│   ├── pyproject.toml
│   └── requirements.in
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── dashboard/       # BotStatusBar, PnLChart, PortfolioPanel, LiveFeed
│   │   │   ├── trades/          # TradeTable (con reasoning expandible)
│   │   │   └── config/          # ConfigPanel (toggle de tickers)
│   │   ├── hooks/               # useWebSocket, usePolling
│   │   ├── services/            # api.ts
│   │   └── types/               # index.ts
│   └── package.json
│
├── .env.example                 # Plantilla de variables de entorno
├── .gitignore
├── .pre-commit-config.yaml
└── SECURITY.md
```

---

## Requisitos previos

- Python 3.11+
- Node.js 18+
- Cuenta gratuita en [NewsAPI](https://newsapi.org) → API key
- Cuenta en [Anthropic](https://console.anthropic.com) → API key (Claude Haiku)

---

## Instalación y puesta en marcha

### 1. Clonar el repositorio

```bash
git clone https://github.com/TU_USUARIO/trading-bot.git
cd trading-bot
```

### 2. Configurar variables de entorno

```bash
cp .env.example .env
# Editar .env con tus API keys reales
```

### 3. Backend

```bash
cd backend

# Crear entorno virtual
python -m venv .venv

# Activar (Windows CMD)
.venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.in

# Arrancar servidor
uvicorn app.main:app --reload --port 8000
```

API disponible en: `http://localhost:8000`  
Documentación interactiva: `http://localhost:8000/docs`

### 4. Frontend

```bash
cd frontend

# Instalar dependencias
npm install

# Arrancar en desarrollo
npm run dev
```

Dashboard disponible en: `http://localhost:5173`

---

## Variables de entorno

Copia `.env.example` a `.env` y rellena los valores:

```env
# Anthropic (Claude Haiku — análisis de sentimiento)
ANTHROPIC_API_KEY=sk-ant-...

# NewsAPI (noticias — tier gratuito)
NEWS_API_KEY=...

# JWT (genera una clave aleatoria segura)
SECRET_KEY=cambia_esto_por_una_clave_segura_de_32_chars

# Entorno
ENVIRONMENT=development
DEBUG=false

# Base de datos
DATABASE_URL=sqlite:///./trading_bot.db

# Bot
BOT_CYCLE_MINUTES=30
NEWS_CACHE_TTL_MINUTES=55
```

> ⚠️ **Nunca commitees el archivo `.env`** — está en `.gitignore` y contiene tus secrets reales.

---

## Cómo funciona el bot

### Ciclo de ejecución (cada 30 min)

```
1. APScheduler dispara el ciclo
2. Para cada ticker (AAPL, MSFT, GOOGL, AMZN, NVDA):
   a. yfinance descarga OHLCV de las últimas 60 velas
   b. pandas-ta calcula RSI, SMA20/50, MACD
   c. Si han pasado >55 min desde el último análisis de noticias:
      → NewsAPI busca headlines del ticker
      → Claude Haiku analiza sentimiento (bullish/bearish/neutral)
      → Resultado cacheado 55 min en SQLite
   d. Strategy combina señales: 60% técnico + 40% sentimiento
   e. Executor decide: BUY / SELL / HOLD
   f. Trade registrado en DB con reasoning completo
3. Portfolio actualizado con P&L real
4. WebSocket notifica al dashboard
```

### Señales técnicas

| Indicador | Señal BUY | Señal SELL |
|---|---|---|
| RSI | < 30 (sobreventa) | > 70 (sobrecompra) |
| SMA | Precio > SMA50 | Precio < SMA50 |
| MACD | Cruce alcista | Cruce bajista |

### Control de costes API

- Claude Haiku se llama **máximo 1 vez por ticker por hora** (caché 55 min)
- Estimación: ~$0.03/día · **límite hard: $5/mes** configurado en Anthropic Console
- NewsAPI: tier gratuito (100 req/día) — suficiente para 5 tickers × 24 ciclos

---

## Dashboard

El frontend muestra en tiempo real:

- **BotStatusBar** — estado del bot (activo/inactivo), próximo ciclo, coste API acumulado
- **PortfolioPanel** — valor total, cash disponible, posiciones abiertas por ticker
- **PnLChart** — gráfico de P&L acumulado (Recharts)
- **LiveFeed** — stream de eventos del bot vía WebSocket
- **TradeTable** — historial de trades con reasoning expandible por trade
- **ConfigPanel** — activar/desactivar tickers mediante toggle buttons

---

## Seguridad

Este proyecto sigue el **Estándar de Desarrollo Capa 1 + Capa 2** (Módulos A, D, L, M):

- 🔐 JWT con expiración de 30 min
- 🛡️ Rate limiting en endpoints sensibles
- 🚫 CORS restringido a `localhost` en desarrollo
- 📋 Secrets solo en variables de entorno (nunca en código)
- 🤖 Límites de gasto en API de IA (rate limiting + caché)
- ✅ Security headers (CSP, HSTS, X-Frame-Options)
- 🔍 Input validation con Pydantic en todos los endpoints
- 🧪 Tests de seguridad: IDOR, auth, rate limit

Ver [`SECURITY.md`](./SECURITY.md) para política completa.

---

## Tests

```bash
cd backend

# Todos los tests con cobertura
pytest --cov=app --cov-report=term-missing

# Solo unitarios
pytest tests/unit/

# Solo integración
pytest tests/integration/

# Audit de seguridad pre-lanzamiento
python audit_prelaunch.py
```

Cobertura mínima configurada: **65%**.

---

## Límites y costes

| Servicio | Tier | Límite | Coste estimado |
|---|---|---|---|
| Anthropic Claude Haiku | API de pago | $5/mes hard limit | ~$0.03/día |
| NewsAPI | Gratuito | 100 req/día | $0 |
| yfinance | Gratuito | Sin límite declarado | $0 |
| SQLite | Local | Sin límite | $0 |

> Este proyecto está diseñado para operar **dentro del tier gratuito** de todos los servicios excepto Anthropic, donde el coste es mínimo (~$0.90/mes en uso normal).

---

## Roadmap

- [ ] Soporte para más tickers (ampliar whitelist)
- [ ] Estrategias adicionales (Bollinger Bands, EMA crossover)
- [ ] Notificaciones por email/Telegram en trades relevantes
- [ ] Export de historial a CSV
- [ ] Modo backtesting con datos históricos
- [ ] Deploy en VPS con Docker + Coolify

---

## Autor

Desarrollado como proyecto de aprendizaje de trading algorítmico.  
Stack decidido y construido siguiendo el **Estándar de Desarrollo FactorIA v3.0**.

---

*Paper trading only — sin dinero real involucrado.*