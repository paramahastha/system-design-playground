# System Design Playground

A web application where users visually design distributed systems and simulate performance metrics — latency, throughput, and bottleneck detection — in real time.

## Features

- **Visual System Designer** — drag-and-drop canvas for API Gateways, Services, Databases, Queues, Caches, Load Balancers
- **Topology Persistence** — save, version, and export system designs
- **Simulation Engine** — tick-based discrete-event simulation with configurable RPS, duration, and concurrency
- **Bottleneck Detection** — automatic identification of saturated components, queue buildups, and latency spikes
- **Metrics Dashboard** — real-time charts for throughput, latency percentiles, and per-component utilization

## Architecture

> **Everything runs in Docker.** No local Python, Node.js, PostgreSQL, or Redis needed.

See [docs/architecture.md](docs/architecture.md) for the full architecture document covering:

1. High-level architecture (6 containers, 1 network)
2. Container architecture (network topology, volumes, ports)
3. Service/module descriptions with directory structures
4. Data flow (inter-container communication, Redis pub/sub bridge)
5. Data model (ER diagram + table schemas)
6. Technology stack rationale
7. Project structure
8. Extensibility model for adding new component types
9. Scaling considerations

## Containers

| Container            | Image                | Port | Role                              |
|----------------------|----------------------|------|-----------------------------------|
| `nginx`              | nginx:alpine         | 80   | Reverse proxy, single entry point |
| `frontend`           | Node 20 + Next.js 14 | 3000 | React SPA with SSR + hot-reload  |
| `api`                | Python 3.12 + FastAPI| 8000 | REST API + WebSocket relay        |
| `simulation-engine`  | Python 3.12          | 8001 | Isolated simulation worker        |
| `postgres`           | postgres:16-alpine   | 5432 | Persistent storage                |
| `redis`              | redis:7-alpine       | 6379 | State cache, pub/sub, rate-limit  |

## Tech Stack

| Layer        | Technology                                              |
|--------------|---------------------------------------------------------|
| Containers   | Docker, Docker Compose                                  |
| Proxy        | Nginx                                                   |
| Frontend     | Next.js 14, React 18, TypeScript, React Flow, Zustand, Recharts |
| API          | Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0 (async) |
| Auth         | python-jose (JWT), passlib (bcrypt)                     |
| Simulation   | Python 3.12, asyncio tick-based engine                  |
| Database     | PostgreSQL 16, asyncpg, Alembic migrations              |
| Cache        | Redis 7 (pub/sub, rate-limiting, simulation state)      |
| Testing      | pytest (Python), Jest (Frontend)                        |
| CI/CD        | GitHub Actions (`docker compose up` in CI)              |

## Getting Started

```bash
# Prerequisites: Docker and Docker Compose only — nothing else needed

# 1. Clone the repository
git clone https://github.com/your-org/system-design-playground.git
cd system-design-playground

# 2. Copy environment variables
cp .env.example .env

# 3. Start everything
docker compose up

# That's it. Open http://localhost in your browser.
```

All source directories are bind-mounted into containers — edit files on your host, changes reflect instantly via hot-reload.

### Useful Commands

```bash
# Start in background
docker compose up -d

# View logs for a specific service
docker compose logs -f api

# Rebuild after dependency changes
docker compose build --no-cache api

# Run tests inside containers
docker compose run --rm api pytest
docker compose run --rm simulation-engine pytest

# Stop everything
docker compose down

# Stop and wipe all data (fresh start)
docker compose down -v
```

## License

MIT
