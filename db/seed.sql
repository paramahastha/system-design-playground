-- ============================================================
-- Seed: Built-in Component Templates
-- ============================================================

INSERT INTO component_templates (type, category, display_name, icon, default_config, config_schema, metrics_schema)
VALUES
    ('api-gateway', 'compute', 'API Gateway', 'globe',
     '{"rateLimit": 1000, "timeout": 30000}',
     '{"type": "object", "properties": {"rateLimit": {"type": "number"}, "timeout": {"type": "number"}}}',
     '{"type": "object", "properties": {"throughput": {"type": "number"}, "latency": {"type": "number"}}}'),

    ('service', 'compute', 'Service', 'server',
     '{"replicas": 1, "latency": 50, "errorRate": 0.001}',
     '{"type": "object", "properties": {"replicas": {"type": "number"}, "latency": {"type": "number"}, "errorRate": {"type": "number"}}}',
     '{"type": "object", "properties": {"throughput": {"type": "number"}, "latency": {"type": "number"}, "utilization": {"type": "number"}}}'),

    ('database', 'storage', 'Database', 'database',
     '{"maxConnections": 100, "readLatency": 10, "writeLatency": 25}',
     '{"type": "object", "properties": {"maxConnections": {"type": "number"}, "readLatency": {"type": "number"}, "writeLatency": {"type": "number"}}}',
     '{"type": "object", "properties": {"activeConnections": {"type": "number"}, "latency": {"type": "number"}, "utilization": {"type": "number"}}}'),

    ('cache', 'storage', 'Cache', 'zap',
     '{"maxMemory": 512, "hitRate": 0.85, "ttl": 3600}',
     '{"type": "object", "properties": {"maxMemory": {"type": "number"}, "hitRate": {"type": "number"}, "ttl": {"type": "number"}}}',
     '{"type": "object", "properties": {"hitRate": {"type": "number"}, "memoryUsage": {"type": "number"}, "latency": {"type": "number"}}}'),

    ('queue', 'messaging', 'Message Queue', 'list',
     '{"maxDepth": 10000, "consumerCount": 1, "processingTime": 100}',
     '{"type": "object", "properties": {"maxDepth": {"type": "number"}, "consumerCount": {"type": "number"}, "processingTime": {"type": "number"}}}',
     '{"type": "object", "properties": {"depth": {"type": "number"}, "throughput": {"type": "number"}, "consumerUtilization": {"type": "number"}}}'),

    ('load-balancer', 'compute', 'Load Balancer', 'shuffle',
     '{"algorithm": "round-robin", "healthCheckInterval": 10000}',
     '{"type": "object", "properties": {"algorithm": {"type": "string", "enum": ["round-robin", "least-connections", "random"]}, "healthCheckInterval": {"type": "number"}}}',
     '{"type": "object", "properties": {"throughput": {"type": "number"}, "activeTargets": {"type": "number"}}}')
ON CONFLICT (type) DO NOTHING;
