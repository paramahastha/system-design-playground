# System Design Playground — Architecture

> **Constraint:** The entire project runs in Docker containers via Docker Compose.
> Developers need only `docker compose up` — no local Python, Node.js, or database installs required.

---

## 1. High-Level Architecture

```
                            ┌─────────────────────┐
                            │      Browser         │
                            └──────────┬──────────┘
                                       │ :80
                            ┌──────────▼──────────┐
                            │   Nginx (Reverse     │
                            │   Proxy Container)   │
                            │                      │
                            │  /         → frontend │
                            │  /api/*    → api      │
                            │  /ws/*     → api      │
                            └──┬──────────────┬────┘
                               │              │
                  ┌────────────▼───┐   ┌──────▼────────────┐
                  │   Frontend     │   │   API Server       │
                  │   Container    │   │   Container        │
                  │                │   │                    │
                  │  Next.js       │   │  Python FastAPI    │
                  │  :3000         │   │  + WebSocket :8000 │
                  └────────────────┘   └───┬──────────┬────┘
                                           │          │
                                    ┌──────▼───┐  ┌───▼───────────┐
                                    │  Redis   │  │  Simulation   │
                                    │  :6379   │  │  Engine       │
                                    │          │  │  Container    │
                                    │ Pub/Sub  │  │               │
                                    │ Cache    │  │  Python :8001 │
                                    └──────────┘  └───┬───────────┘
                                         │            │
                                    ┌────▼────────────▼──┐
                                    │    PostgreSQL      │
                                    │    :5432           │
                                    └────────────────────┘
```

### Container Summary

| Container            | Image / Build        | Port | Role                                          |
|----------------------|----------------------|------|-----------------------------------------------|
| `nginx`              | nginx:alpine         | 80   | Reverse proxy, single entry point             |
| `frontend`           | Node 20 + Next.js    | 3000 | React SPA with server-side rendering          |
| `api`                | Python 3.12 + FastAPI| 8000 | REST API + WebSocket relay                    |
| `simulation-engine`  | Python 3.12          | 8001 | Simulation worker (separate process)          |
| `postgres`           | postgres:16-alpine   | 5432 | Persistent storage                            |
| `redis`              | redis:7-alpine       | 6379 | Simulation state, pub/sub, rate-limiting      |

---

## 2. Container Architecture

### 2.1 Network

All containers on bridge network `sdp-network`. Services communicate by container name:

```
nginx     → frontend:3000, api:8000
api       → postgres:5432, redis:6379, simulation-engine:8001
sim-engine→ postgres:5432, redis:6379
```

### 2.2 Inter-Container Communication

| Path                        | Protocol        | Purpose                      |
|-----------------------------|-----------------|------------------------------|
| Browser → Nginx             | HTTP / WS       | Single entry point           |
| Nginx → Frontend            | HTTP            | Next.js pages + HMR         |
| Nginx → API                 | HTTP / WS       | Proxy REST + WebSocket       |
| API → Simulation Engine     | HTTP (internal) | Trigger/stop simulations     |
| API ↔ Redis                 | Redis protocol  | Subscribe to tick metrics    |
| Sim Engine → Redis          | Redis protocol  | Publish tick metrics         |
| API / Engine → PostgreSQL   | TCP/SQL         | Data persistence             |

### 2.3 Dependency Chain

```
postgres ─┐
           ├──► api ──────────► nginx
redis ────┤
           ├──► simulation-engine
frontend ─────────────────────► nginx
```

Health checks ensure containers start in the correct order.

---

## 3. Services / Modules

### 3.1 API Server (`services/api`)

Python FastAPI application — the public-facing backend.

```
services/api/
├── Dockerfile
├── requirements.txt
├── pyproject.toml
├── app/
│   ├── main.py                  # FastAPI app, route registration
│   ├── core/
│   │   ├── config.py            # Pydantic Settings (env vars)
│   │   ├── database.py          # Async SQLAlchemy engine + session
│   │   ├── redis.py             # Redis async client
│   │   └── security.py          # JWT + password hashing
│   ├── models/
│   │   └── __init__.py          # SQLAlchemy ORM models
│   ├── routes/
│   │   ├── auth.py              # Register / login
│   │   ├── topologies.py        # CRUD topologies
│   │   ├── simulations.py       # Start / status / results
│   │   └── components.py        # List component templates
│   ├── services/
│   │   └── engine_client.py     # HTTP client → simulation-engine:8001
│   ├── middleware/
│   │   └── rate_limiter.py      # Token-bucket via Redis
│   └── ws/
│       └── simulation_relay.py  # Redis pub/sub → WebSocket bridge
└── tests/
    └── test_health.py
```

### 3.2 Simulation Engine (`services/simulation-engine`)

Separate container — isolated compute, independent scaling.

```
services/simulation-engine/
├── Dockerfile
├── requirements.txt
├── pyproject.toml
├── app/
│   ├── server.py                # FastAPI internal server (/run, /stop, /health)
│   ├── core/
│   │   ├── config.py            # Settings
│   │   ├── runner.py            # SimulationRunner — tick loop manager
│   │   ├── clock.py             # Virtual clock
│   │   └── event_queue.py       # Priority queue for discrete events
│   ├── models/
│   │   ├── base_component.py    # ABC for all component models
│   │   ├── api_gateway.py       # Rate-limiting model
│   │   ├── service_node.py      # Request processing with latency
│   │   ├── database_node.py     # Connection pool model
│   │   ├── cache_node.py        # Hit/miss ratio model
│   │   ├── queue_node.py        # Producer/consumer with backpressure
│   │   └── load_balancer.py     # Round-robin, least-connections
│   ├── metrics/
│   │   └── collector.py         # Per-tick aggregation (p50/p95/p99)
│   ├── analysis/
│   │   └── bottleneck_detector.py  # Utilization/queue/latency alerts
│   └── registry/
│       └── component_registry.py   # Type → model class mapping
└── tests/
    └── test_registry.py
```

### 3.3 Frontend (`services/frontend`)

Next.js 14 application with React Flow for the visual canvas.

```
services/frontend/
├── Dockerfile                   # Multi-stage: dev + prod targets
├── package.json
├── next.config.js
├── tsconfig.json
├── src/
│   ├── app/
│   │   ├── layout.tsx           # Root layout
│   │   └── page.tsx             # Home page — renders Canvas
│   ├── components/
│   │   ├── canvas/
│   │   │   └── Canvas.tsx       # React Flow drag-and-drop designer
│   │   ├── dashboard/
│   │   │   └── MetricsDashboard.tsx  # Recharts metrics display
│   │   └── panels/
│   │       └── PropertyPanel.tsx     # Component config editor
│   ├── hooks/
│   │   └── useSimulationSocket.ts    # WebSocket subscription hook
│   ├── stores/
│   │   ├── topologyStore.ts     # Zustand — topology state
│   │   └── simulationStore.ts   # Zustand — simulation state
│   ├── lib/
│   │   └── api.ts               # Typed fetch client
│   ├── types/
│   │   └── index.ts             # Shared TypeScript types
│   └── styles/
│       └── globals.css
└── public/
```

---

## 4. Data Flow

### 4.1 Run Simulation

```
Browser → Nginx :80 (POST /api/simulations)
  → API container :8000
  → Verify JWT, validate input
  → Create SimulationRun row (status=pending) in PostgreSQL
  → HTTP POST to simulation-engine:8001/run { run_id, topology_id, params }
  → Engine loads topology graph, initializes component models
  → Tick loop:
      Each tick:
        1. Inject synthetic requests
        2. Walk graph, each component processes with latency model
        3. Bottleneck Detector evaluates thresholds
        4. PUBLISH metrics to Redis channel sim:{run_id}:tick
  → API subscribes to Redis channel → relays via WebSocket to browser
  → On completion: Engine persists results to PostgreSQL
```

### 4.2 Real-Time Metrics (Redis Pub/Sub Bridge)

```
Simulation Engine → PUBLISH sim:{run_id}:tick → Redis
API Server        → SUBSCRIBE sim:{run_id}:tick → WebSocket emit → Browser
```

---

## 5. Technology Stack

| Layer              | Technology                 | Rationale                                        |
|--------------------|----------------------------|--------------------------------------------------|
| **Containers**     | Docker + Docker Compose    | Zero local installs, reproducible environments   |
| **Reverse Proxy**  | Nginx                      | Single entry point, WS upgrade, no CORS issues   |
| **Frontend**       | Next.js 14 + TypeScript    | SSR, file-based routing, React ecosystem         |
| Canvas             | React Flow (@xyflow/react) | Purpose-built node-graph editor                  |
| State              | Zustand                    | Lightweight state management                     |
| Charts             | Recharts                   | Declarative metrics dashboards                   |
| **API**            | Python 3.12 + FastAPI      | Async, auto-docs, Pydantic validation            |
| ORM                | SQLAlchemy 2.0 (async)     | Mature, async support, Alembic migrations        |
| Auth               | python-jose + passlib      | JWT tokens, bcrypt hashing                       |
| **Simulation**     | Python 3.12                | Shared models with API, easy to extend           |
| **Database**       | PostgreSQL 16              | JSONB for flexible configs, relational integrity |
| **Cache / PubSub** | Redis 7                    | Tick streaming, rate-limiting, simulation state  |
