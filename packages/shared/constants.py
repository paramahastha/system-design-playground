"""Shared constants and default thresholds."""

# Bottleneck detection thresholds
UTILIZATION_WARNING = 0.80
UTILIZATION_CRITICAL = 0.95
QUEUE_GROWTH_TICKS = 5           # Alert if queue grows for N consecutive ticks
LATENCY_SPIKE_FACTOR = 2.0      # Alert if p99 > baseline * factor

# Simulation defaults
DEFAULT_TICK_INTERVAL_MS = 100   # Virtual time per tick
MAX_SIMULATION_TICKS = 10_000
