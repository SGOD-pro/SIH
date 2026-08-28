// src/types/api.ts
// All API request and response types — mirrors backend api.md §11-16

export interface LocationIn {
  latitude: number;
  longitude: number;
}

export interface RecommendationRequest {
  commodity: string;
  quantity_kg: number;
  location?: LocationIn;
  district?: string;
  max_markets?: number;
}

export interface QueryEcho {
  commodity: string;
  quantity_kg: number;
  quantity_quintals: number;
  location?: LocationIn;
  district?: string;
}

export interface MarketResult {
  market_id: string;
  market_name: string;
  district: string;
  state: string;
  distance_km: number;
  modal_price_per_quintal: number;
  quantity_quintals: number;
  gross_revenue: number;
  transport_cost: number;
  net_return: number;
  trend_7d_percent: number | null;
  trend_7d_direction: string;
  trend_30d_percent: number | null;
  trend_30d_direction: string;
  perishability: string;
  data_date: string;
  data_age_days: number | null;
}

export interface RecommendationSummary {
  action: 'SELL_NOW' | 'WAIT' | 'NO_STRONG_SIGNAL';
  reason_code: string;
  market_id: string;
  market_name: string;
  net_return: number;
}

export interface ConfidenceOut {
  level: 'HIGH' | 'MEDIUM' | 'LOW';
  reason: string;
  data_age_days: number | null;
}

export interface RecommendationResponseData {
  query: QueryEcho;
  recommendation: RecommendationSummary;
  markets: MarketResult[];
  confidence: ConfidenceOut;
  explanation: string;
  freight_rate_assumption: number;
  freight_rate_note: string;
}

export interface RecommendationResponse {
  data: RecommendationResponseData;
}

export interface CommodityOut {
  id: string;
  name: string;
  perishability: 'PERISHABLE' | 'SEMI_DURABLE' | 'DURABLE';
}

export interface CommoditiesResponse {
  data: CommodityOut[];
}

export interface MandiOut {
  id: string;
  name: string;
  state: string;
  district: string;
  latitude: number;
  longitude: number;
}

export interface MarketsResponse {
  data: MandiOut[];
}

export interface ApiError {
  error: {
    code: string;
    message: string;
    details?: unknown;
  };
}
