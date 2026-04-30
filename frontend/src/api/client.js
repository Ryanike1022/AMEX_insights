/**
 * api/client.js — API client
 *
 * Single source of truth for every backend call.
 */

const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

// ── Custom error class ───────────────────────────────────────────────────────
export class ApiError extends Error {
  constructor(message, status, url) {
    super(message);
    this.name   = "ApiError";
    this.status = status;
    this.url    = url;
  }
}

// ── Core fetch wrapper ───────────────────────────────────────────────────────
async function request(path, params = null) {
  let url = `${BASE_URL}${path}`;

  if (params && Object.keys(params).length > 0) {
    const cleaned = Object.fromEntries(
      Object.entries(params).filter(([, v]) => v !== undefined && v !== null)
    );
    const qs = new URLSearchParams(cleaned).toString();
    if (qs) url += `?${qs}`;
  }

  let res;
  try {
    res = await fetch(url, {
      method:  "GET",
      headers: { "Accept": "application/json" },
    });
  } catch {
    throw new ApiError("Network error — is the backend running?", 0, url);
  }

  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail || JSON.stringify(body);
    } catch { /* response wasn't JSON */ }
    throw new ApiError(detail, res.status, url);
  }

  return res.json();
}


// ═══════════════════════════════════════════════════════════════════════════════
// API surface
// ═══════════════════════════════════════════════════════════════════════════════

export const api = {

  health: () => request("/health"),

  overview: {
    summary:    ()             => request("/api/overview/summary"),
    kpis:       ()             => request("/api/overview/kpis"),
    monthly:    ()             => request("/api/overview/monthly"),
    categories: (params = {})  => request("/api/overview/categories", params),
  },

  cards: {
    spend:   (params = {}) => request("/api/cards/spend", params),
    heatmap: ()            => request("/api/cards/heatmap"),
    monthly: ()            => request("/api/cards/monthly"),
    top:     (params = {}) => request("/api/cards/top", params),
  },

  categories: {
    spend:    (params = {}) => request("/api/categories/spend",    params),
    mom:      (params = {}) => request("/api/categories/mom",      params),
    sub:      (params = {}) => request("/api/categories/sub",      params),
    byCard:   (params = {}) => request("/api/categories/by-card",  params),
  },

  segments: {
    age:        (params = {}) => request("/api/segments/age",        params),
    geography:  (params = {}) => request("/api/segments/geography",  params),
    income:     (params = {}) => request("/api/segments/income",     params),
    cross:      (params = {}) => request("/api/segments/cross",      params),
  },

  holiday: {
    uplift:     ()            => request("/api/holiday/uplift"),
    split:      ()            => request("/api/holiday/split"),
    byCard:     (params = {}) => request("/api/holiday/by-card",    params),
    categories: ()            => request("/api/holiday/categories"),
  },

  macro: {
    tiers:    () => request("/api/macro/tiers"),
    wallet:   () => request("/api/macro/wallet"),
    themes:   () => request("/api/macro/themes"),
    context:  () => request("/api/macro/context"),
  },

  campaigns: {
    summary:    () => request("/api/campaigns/summary"),
    spendRamp:  () => request("/api/campaigns/spend-ramp"),
    newMembers: () => request("/api/campaigns/new-members"),
  },
};

export default api;