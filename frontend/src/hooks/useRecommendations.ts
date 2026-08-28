// src/hooks/useRecommendations.ts
// Thin hook that wires the API call to the Zustand store.
// Components call this hook; they never touch the store or API directly.
import { useCallback } from 'react';
import { getRecommendations, ApiError } from '@/services/api';
import { useRecommendationStore } from '@/store/recommendationStore';
import type { RecommendationRequest } from '@/types/api';

export function useRecommendations() {
  const store = useRecommendationStore();

  const fetch = useCallback(async (req: RecommendationRequest) => {
    store.setLoading();
    try {
      const res = await getRecommendations(req);
      store.setSuccess(res.data, req);
    } catch (err) {
      const msg = err instanceof ApiError ? err.message : 'An unexpected error occurred.';
      store.setError(msg);
    }
  }, [store]);

  return {
    data: store.current,
    status: store.status,
    error: store.error,
    history: store.history,
    fetch,
    reset: store.reset,
    restoreFromHistory: store.restoreFromHistory,
    clearHistory: store.clearHistory,
  };
}
