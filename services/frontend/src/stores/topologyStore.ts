import { create } from "zustand";

export interface TopologyState {
  topologyId: string | null;
  name: string;
  setTopology: (id: string, name: string) => void;
}

export const useTopologyStore = create<TopologyState>((set) => ({
  topologyId: null,
  name: "Untitled",
  setTopology: (id, name) => set({ topologyId: id, name }),
}));
