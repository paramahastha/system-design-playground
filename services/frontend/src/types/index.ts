/** Shared TypeScript types matching the backend Pydantic schemas. */

export interface Position {
  x: number;
  y: number;
}

export interface ComponentNode {
  id: string;
  type: string;
  label: string;
  config: Record<string, unknown>;
  position: Position;
}

export interface ConnectionEdge {
  id: string;
  sourceId: string;
  targetId: string;
  protocol: string;
  properties: Record<string, unknown>;
}

export interface Topology {
  id: string;
  name: string;
  version: number;
  components: ComponentNode[];
  connections: ConnectionEdge[];
}

export interface TickPayload {
  run_id: string;
  tick: number;
  throughput: number;
  avg_latency: number;
  per_component: Record<string, ComponentMetrics>;
  alerts: BottleneckAlert[];
}

export interface ComponentMetrics {
  throughput: number;
  latency: number;
  utilization: number;
  error_rate: number;
  queue_depth: number;
}

export interface BottleneckAlert {
  component_id: string;
  severity: "warning" | "critical";
  signal: string;
  value: number;
}
