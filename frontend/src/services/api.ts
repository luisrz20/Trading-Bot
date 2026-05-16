// src/services/api.ts
// Cliente API — todas las llamadas al backend FastAPI
// Sin tokens en localStorage (Módulo D — Capa 2)

import type { BotConfig, BotStatus, Portfolio, Trade, TradeStats } from "../types";

const BASE = "/api";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    credentials: "include", // HttpOnly cookie auth
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(err.detail ?? "Request failed");
  }
  return res.json() as Promise<T>;
}

// --- Portfolio ---
export const getPortfolio = () => request<Portfolio>("/portfolio/");

// --- Trades ---
export const getTrades = (limit = 50, ticker?: string) => {
  const params = new URLSearchParams({ limit: String(limit) });
  if (ticker) params.set("ticker", ticker);
  return request<Trade[]>(`/trades/?${params}`);
};
export const getTradeStats = () => request<TradeStats>("/trades/stats");

// --- Config & Status ---
export const getBotConfig  = () => request<BotConfig>("/config/");
export const getBotStatus  = () => request<BotStatus>("/config/status");
export const startBot      = () => request<{ message: string }>("/config/start",  { method: "POST" });
export const stopBot       = () => request<{ message: string }>("/config/stop",   { method: "POST" });

// --- Health ---
export const getHealth = () => fetch("/health").then(r => r.json());
