import { create } from "zustand";

export interface SimulationState {
  runId: string | null;
  status: "idle" | "running" | "completed" | "failed";
  setRun: (id: string, status: SimulationState["status"]) => void;
  reset: () => void;
}

export const useSimulationStore = create<SimulationState>((set) => ({
  runId: null,
  status: "idle",
  setRun: (id, status) => set({ runId: id, status }),
  reset: () => set({ runId: null, status: "idle" }),
}));
