// src/store/recommendationStore.ts
// Zustand global store for recommendation state + history
import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { RecommendationResponseData, RecommendationRequest } from '@/types/api';

export interface HistoryEntry {
  id: string;
  request: RecommendationRequest;
  response: RecommendationResponseData;
  timestamp: number;
}

type Status = 'idle' | 'loading' | 'success' | 'error';

interface RecommendationState {
  // Current query
  current: RecommendationResponseData | null;
  status: Status;
  error: string | null;
  lastRequest: RecommendationRequest | null;

  // History (persisted to localStorage, last 5 queries)
  history: HistoryEntry[];

  // Actions
  setLoading: () => void;
  setSuccess: (data: RecommendationResponseData, req: RecommendationRequest) => void;
  setError: (message: string) => void;
  reset: () => void;
  restoreFromHistory: (entry: HistoryEntry) => void;
  clearHistory: () => void;
}

export const useRecommendationStore = create<RecommendationState>()(
  persist(
    (set, get) => ({
      current: null,
      status: 'idle',
      error: null,
      lastRequest: null,
      history: [],

      setLoading: () =>
        set({ status: 'loading', error: null }),

      setSuccess: (data, req) => {
        const entry: HistoryEntry = {
          id: `${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
          request: req,
          response: data,
          timestamp: Date.now(),
        };
        const history = [entry, ...get().history].slice(0, 5); // keep last 5
        set({ current: data, status: 'success', error: null, lastRequest: req, history });
      },

      setError: (message) =>
        set({ status: 'error', error: message, current: null }),

      reset: () =>
        set({ current: null, status: 'idle', error: null, lastRequest: null }),

      restoreFromHistory: (entry) =>
        set({ current: entry.response, status: 'success', lastRequest: entry.request }),

      clearHistory: () =>
        set({ history: [] }),
    }),
    {
      name: 'mandi-intel-recommendations',
      // Only persist history, not the in-flight status
      partialize: (state) => ({ history: state.history }),
    },
  ),
);
