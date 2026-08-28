// src/store/voiceStore.ts
// In-memory audio caching with persisted user preferences.
// Audio payloads (~2.4MB) are cached in-memory (JS Heap) to avoid browser localStorage 5MB QuotaExceededError.

import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export interface CachedAudio {
  audioBase64: string;
  contentType: string;
  timestamp: number;
}

// Clear legacy bloated localStorage key if present
try {
  if (typeof window !== 'undefined' && window.localStorage) {
    window.localStorage.removeItem('amulya-voice-cache');
  }
} catch {
  // Ignore
}

// In-memory LRU audio cache (Max 20 audio recordings)
const inMemoryAudioCache = new Map<string, CachedAudio>();
const MAX_CACHE_ITEMS = 20;

function createCacheKey(text: string, lang: string, speaker: string): string {
  const clean = text.trim().slice(0, 150).replace(/\s+/g, ' ');
  return `${lang}::${speaker}::${clean}`;
}

interface VoicePreferenceState {
  selectedLanguage: string;
  setSelectedLanguage: (lang: string) => void;
  getCachedAudio: (text: string, lang: string, speaker: string) => CachedAudio | null;
  cacheAudio: (text: string, lang: string, speaker: string, audioBase64: string, contentType: string) => void;
  clearCache: () => void;
}

export const useVoiceStore = create<VoicePreferenceState>()(
  persist(
    (set) => ({
      selectedLanguage: 'en-IN',

      setSelectedLanguage: (lang: string) => set({ selectedLanguage: lang }),

      getCachedAudio: (text: string, lang: string, speaker: string) => {
        const key = createCacheKey(text, lang, speaker);
        return inMemoryAudioCache.get(key) || null;
      },

      cacheAudio: (text: string, lang: string, speaker: string, audioBase64: string, contentType: string) => {
        try {
          const key = createCacheKey(text, lang, speaker);
          
          // LRU eviction if cache exceeds capacity
          if (inMemoryAudioCache.size >= MAX_CACHE_ITEMS) {
            const oldestKey = inMemoryAudioCache.keys().next().value;
            if (oldestKey) inMemoryAudioCache.delete(oldestKey);
          }

          inMemoryAudioCache.set(key, {
            audioBase64,
            contentType,
            timestamp: Date.now(),
          });
        } catch (e) {
          console.warn('Could not cache audio in memory:', e);
        }
      },

      clearCache: () => {
        inMemoryAudioCache.clear();
      },
    }),
    {
      name: 'amulya-voice-preferences',
      partialize: (state) => ({ selectedLanguage: state.selectedLanguage }),
    },
  ),
);
