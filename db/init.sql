-- ============================================================
-- System Design Playground — Schema Initialization
-- Runs automatically on first `docker compose up`
-- ============================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ── Users ────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id            UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email         VARCHAR(255) NOT NULL UNIQUE,
    name          VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at    TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

-- ── Component Templates ─────────────────────────────────────
CREATE TABLE IF NOT EXISTS component_templates (
    id             UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    type           VARCHAR(100) NOT NULL UNIQUE,
    category       VARCHAR(50)  NOT NULL,
    display_name   VARCHAR(255) NOT NULL,
    icon           VARCHAR(100) NOT NULL DEFAULT 'box',
    default_config JSONB        NOT NULL DEFAULT '{}',
    config_schema  JSONB        NOT NULL DEFAULT '{}',
    metrics_schema JSONB        NOT NULL DEFAULT '{}'
);

-- ── Topologies ───────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS topologies (
    id           UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id      UUID         NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name         VARCHAR(255) NOT NULL,
    description  TEXT         NOT NULL DEFAULT '',
    canvas_state JSONB        NOT NULL DEFAULT '{}',
    version      INTEGER      NOT NULL DEFAULT 1,
    created_at   TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_at   TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_topologies_user_id ON topologies(user_id);

-- ── Components ───────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS components (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    topology_id UUID         NOT NULL REFERENCES topologies(id) ON DELETE CASCADE,
    type        VARCHAR(100) NOT NULL,
    label       VARCHAR(255) NOT NULL,
    config      JSONB        NOT NULL DEFAULT '{}',
    position    JSONB        NOT NULL DEFAULT '{"x": 0, "y": 0}'
);

CREATE INDEX IF NOT EXISTS idx_components_topology_id ON components(topology_id);

-- ── Connections ──────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS connections (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    topology_id UUID         NOT NULL REFERENCES topologies(id) ON DELETE CASCADE,
    source_id   UUID         NOT NULL REFERENCES components(id) ON DELETE CASCADE,
    target_id   UUID         NOT NULL REFERENCES components(id) ON DELETE CASCADE,
    protocol    VARCHAR(50)  NOT NULL DEFAULT 'HTTP',
    properties  JSONB        NOT NULL DEFAULT '{}'
);

CREATE INDEX IF NOT EXISTS idx_connections_topology_id ON connections(topology_id);

-- ── Simulation Runs ─────────────────────────────────────────
DO $$ BEGIN
    CREATE TYPE simulation_status AS ENUM ('pending', 'running', 'completed', 'failed');
EXCEPTION
    WHEN duplicate_object THEN NULL;
END $$;

CREATE TABLE IF NOT EXISTS simulation_runs (
    id          UUID              PRIMARY KEY DEFAULT uuid_generate_v4(),
    topology_id UUID              NOT NULL REFERENCES topologies(id) ON DELETE CASCADE,
    status      simulation_status NOT NULL DEFAULT 'pending',
    parameters  JSONB             NOT NULL DEFAULT '{}',
    results     JSONB             NOT NULL DEFAULT '{}',
    started_at  TIMESTAMPTZ,
    finished_at TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_simulation_runs_topology_id ON simulation_runs(topology_id);
CREATE INDEX IF NOT EXISTS idx_simulation_runs_status      ON simulation_runs(status);
