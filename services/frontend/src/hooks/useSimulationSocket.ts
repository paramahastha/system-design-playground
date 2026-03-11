"use client";

import { useEffect, useRef, useCallback } from "react";

/**
 * Hook to subscribe to simulation tick events over WebSocket.
 */
export function useSimulationSocket(
  runId: string | null,
  onTick: (data: Record<string, unknown>) => void,
) {
  const wsRef = useRef<WebSocket | null>(null);

  const connect = useCallback(() => {
    if (!runId) return;
    const protocol = window.location.protocol === "https:" ? "wss" : "ws";
    const ws = new WebSocket(`${protocol}://${window.location.host}/ws/simulations/${runId}`);

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        onTick(data);
      } catch {
        // ignore parse errors
      }
    };

    wsRef.current = ws;
  }, [runId, onTick]);

  useEffect(() => {
    connect();
    return () => wsRef.current?.close();
  }, [connect]);
}
