// src/services/api.ts
// ALL backend HTTP calls go through this file. No other file may call fetch() directly.

import type {
  CommoditiesResponse,
  MarketsResponse,
  RecommendationRequest,
  RecommendationResponse,
} from '@/types/api';

const BASE_URL = (import.meta.env.VITE_API_BASE_URL as string | undefined) ?? '';

export class ApiError extends Error {
  constructor(
    public readonly code: string,
    message: string,
    public readonly status: number,
    public readonly details?: unknown,
  ) {
    super(message);
    this.name = 'ApiError';
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const url = `${BASE_URL}/api/v1${path}`;
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json', ...init?.headers },
    ...init,
  });

  if (!res.ok) {
    let code = 'API_ERROR';
    let message = `HTTP ${res.status}`;
    let details: unknown;
    try {
      const body = (await res.json()) as { error?: { code: string; message: string; details?: unknown } };
      if (body.error) {
        code = body.error.code;
        message = body.error.message;
        details = body.error.details;
      }
    } catch {
      // ignore parse failure
    }
    throw new ApiError(code, message, res.status, details);
  }

  return res.json() as Promise<T>;
}

// ── Public API functions ──────────────────────────────────────────────────────

export function getRecommendations(body: RecommendationRequest): Promise<RecommendationResponse> {
  return request<RecommendationResponse>('/recommendations', {
    method: 'POST',
    body: JSON.stringify(body),
  });
}

export function getCommodities(): Promise<CommoditiesResponse> {
  return request<CommoditiesResponse>('/commodities');
}

export function getMarkets(params?: { state?: string; commodity?: string }): Promise<MarketsResponse> {
  const qs = new URLSearchParams();
  if (params?.state) qs.set('state', params.state);
  if (params?.commodity) qs.set('commodity', params.commodity);
  const query = qs.toString() ? `?${qs}` : '';
  return request<MarketsResponse>(`/markets${query}`);
}

export function getHealth(): Promise<{ status: string }> {
  return request<{ status: string }>('/health');
}

export function synthesizeVoice(
  text: string,
  targetLanguageCode = 'hi-IN',
  speaker = 'ritu',
  pace = 1.15,
  speechSampleRate = 22050,
): Promise<{ data: { audio_base64: string; content_type: string; translated_text?: string } }> {
  return request<{ data: { audio_base64: string; content_type: string; translated_text?: string } }>('/voice/synthesize', {
    method: 'POST',
    body: JSON.stringify({
      text,
      target_language_code: targetLanguageCode,
      speaker,
      pace,
      speech_sample_rate: speechSampleRate,
    }),
  });
}

export async function transcribeVoice(audioBlob: Blob, languageCode = 'hi-IN'): Promise<{ data: { text: string; language_code: string } }> {
  const formData = new FormData();
  formData.append('file', audioBlob, 'voice.wav');
  formData.append('language_code', languageCode);

  const url = `${BASE_URL}/api/v1/voice/transcribe`;
  const res = await fetch(url, {
    method: 'POST',
    body: formData,
  });

  if (!res.ok) {
    let code = 'VOICE_ERROR';
    let message = `HTTP ${res.status}`;
    try {
      const body = (await res.json()) as { error?: { code: string; message: string } };
      if (body.error) {
        code = body.error.code;
        message = body.error.message;
      }
    } catch {
      // ignore
    }
    throw new ApiError(code, message, res.status);
  }

  return res.json() as Promise<{ data: { text: string; language_code: string } }>;
}
