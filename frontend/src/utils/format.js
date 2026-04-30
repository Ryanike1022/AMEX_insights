/**
 * format.js — Utility functions for formatting data
 * Exported as { fmt } for use in components.
 */

// ── Number formatting ────────────────────────────────────────────────────────
export const fmt = {
  // Currency (USD)
  currency: (value) => {
    if (value == null) return "$0";
    return new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: "USD",
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(value);
  },

  // Compact currency (e.g., $1.2M)
  currencyCompact: (value) => {
    if (value == null) return "$0";
    return new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: "USD",
      notation: "compact",
      minimumFractionDigits: 0,
      maximumFractionDigits: 1,
    }).format(value);
  },

  // Percentage
  percent: (value, decimals = 1) => {
    if (value == null) return "0%";
    return `${(value * 100).toFixed(decimals)}%`;
  },

  // Number with commas
  number: (value) => {
    if (value == null) return "0";
    return new Intl.NumberFormat("en-US").format(value);
  },

  // Compact number (e.g., 1.2M)
  numberCompact: (value) => {
    if (value == null) return "0";
    return new Intl.NumberFormat("en-US", {
      notation: "compact",
      minimumFractionDigits: 0,
      maximumFractionDigits: 1,
    }).format(value);
  },

  // Date (MM/DD/YYYY)
  date: (dateStr) => {
    if (!dateStr) return "";
    const date = new Date(dateStr);
    return date.toLocaleDateString("en-US");
  },

  // Month-Year (Dec 2025)
  monthYear: (monthKey) => {
    if (!monthKey) return "";
    const [month, year] = monthKey.split(/(\d{4})/);
    const date = new Date(`${month} 1, ${year}`);
    return date.toLocaleDateString("en-US", { month: "short", year: "numeric" });
  },

  // Compact with units (k, M, B)
  k: (value) => {
    if (value == null) return "0k";
    if (Math.abs(value) >= 1e9) return `${(value / 1e9).toFixed(1)}B`;
    if (Math.abs(value) >= 1e6) return `${(value / 1e6).toFixed(1)}M`;
    if (Math.abs(value) >= 1e3) return `${(value / 1e3).toFixed(1)}k`;
    return value.toString();
  },

  mn: (value) => {
    if (value == null) return "0M";
    return `${(value / 1e6).toFixed(1)}M`;
  },

  bn: (value) => {
    if (value == null) return "0B";
    return `${(value / 1e9).toFixed(1)}B`;
  },
};
