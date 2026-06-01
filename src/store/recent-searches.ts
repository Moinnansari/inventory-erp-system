"use client";

import { create } from "zustand";
import { persist } from "zustand/middleware";

type RecentSearchesState = {
  recent: string[];
  add: (query: string) => void;
  remove: (query: string) => void;
  clear: () => void;
};

const MAX = 8;

export const useRecentSearches = create<RecentSearchesState>()(
  persist(
    (set, get) => ({
      recent: [],
      add: (query) => {
        const q = query.trim();
        if (!q) return;
        const prev = get().recent.filter((x) => x.toLowerCase() !== q.toLowerCase());
        set({ recent: [q, ...prev].slice(0, MAX) });
      },
      remove: (query) =>
        set({
          recent: get().recent.filter((x) => x.toLowerCase() !== query.toLowerCase()),
        }),
      clear: () => set({ recent: [] }),
    }),
    { name: "inventory-erp.recent-searches.v1" },
  ),
);

