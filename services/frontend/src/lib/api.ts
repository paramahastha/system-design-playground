const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "/api";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...options?.headers },
    ...options,
  });
  if (!res.ok) throw new Error(`API ${res.status}: ${await res.text()}`);
  return res.json();
}

export const api = {
  // ── Topologies ──
  getTopology: (id: string) => request(`/topologies/${id}`),
  createTopology: (name: string) => request("/topologies/", { method: "POST", body: JSON.stringify({ name }) }),
  deleteTopology: (id: string) => request(`/topologies/${id}`, { method: "DELETE" }),

  // ── Simulations ──
  startSimulation: (topologyId: string, params: Record<string, number>) =>
    request("/simulations/", { method: "POST", body: JSON.stringify({ topology_id: topologyId, ...params }) }),
  getSimulation: (id: string) => request(`/simulations/${id}`),

  // ── Components ──
  getTemplates: () => request("/components/templates"),
};
