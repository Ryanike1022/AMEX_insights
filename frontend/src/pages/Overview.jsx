/**
 * Overview.jsx — Portfolio Overview page
 *
 * Layout:
 *   ┌── Page header ────────────────────────────────────────────┐
 *   │ PORTFOLIO OVERVIEW                                         │
 *   │ Three-month spend snapshot                                 │
 *   ├──────────────────────────────────────────────────────────┤
 *   │ ┌──KPI──┐ ┌──KPI──┐ ┌──KPI──┐ ┌──KPI──┐                  │
 *   ├──────────────────────────────────────────────────────────┤
 *   │ ┌── Monthly Spend Trend (full width) ────────────────┐   │
 *   ├──────────────────────────────────────────────────────────┤
 *   │ ┌── Category × Month ──┐ ┌── New Members ───────────┐   │
 *   └──────────────────────────────────────────────────────────┘
 */

import { useEffect, useState } from "react";
import {
  BarChart, Bar, Line, ComposedChart,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend,
  ResponsiveContainer,
} from "recharts";

import KPICard         from "../components/KPICard";
import ChartContainer  from "../components/ChartContainer";
import { chartTheme, DarkTooltip } from "../components/chartTheme";
import { api }         from "../api/client";
import { colors, fonts, fontSize, fontWeight, space } from "../theme";
import { fmt }         from "../utils/format";

// ── Category color mapping (consistent across all pages) ─────────────────────
const CAT_COLORS = {
  "Travel":                 colors.chart[1],
  "Retail":                 colors.chart[2],
  "Dining":                 colors.chart[6],
  "Grocery":                colors.chart[3],
  "Lifestyle Experiences":  colors.chart[5],
  "Entertainment":          colors.chart[4],
  "Fuel & Transit":         colors.chart[7],
};

// Friendly month labels (DEC2024 → Dec '24)
const MONTH_LABELS = {
  "DEC2024": "Dec '24",
  "NOV2025": "Nov '25",
  "DEC2025": "Dec '25",
};


export default function Overview() {
  // ── State ─────────────────────────────────────────────────────────────────
  const [summary,    setSummary]    = useState(null);
  const [monthly,    setMonthly]    = useState([]);
  const [catMonthly, setCatMonthly] = useState([]);
  const [loading,    setLoading]    = useState(true);
  const [error,      setError]      = useState(null);

  // ── Fetch data on mount ────────────────────────────────────────────────────
  useEffect(() => {
    let cancelled = false;

    (async () => {
      try {
        setLoading(true);
        const [s, m, c] = await Promise.all([
          api.overview.summary(),
          api.overview.monthly(),
          api.overview.categories(),
        ]);
        if (cancelled) return;
        setSummary(s);
        setMonthly(m);
        setCatMonthly(c);
        setError(null);
      } catch (e) {
        if (cancelled) return;
        setError(e.message || "Failed to load overview data.");
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();

    return () => { cancelled = true; };
  }, []);

  // Reshape category-by-month into stacked bar format
  const stackedCat   = reshapeCategoryByMonth(catMonthly);
  const monthlyChart = monthly.map(m => ({
    ...m,
    label: MONTH_LABELS[m.month_key] || m.month_key,
  }));

  // ──────────────────────────────────────────────────────────────────────────
  return (
    <div style={{ animation: "fadeIn 300ms ease-out" }}>

      {/* ── Page header ── */}
      <PageHeader
        title="PORTFOLIO OVERVIEW"
        subtitle="Three-month spend snapshot · Dec 2024 · Nov 2025 · Dec 2025"
      />

      {/* ── KPI row ── */}
      <div style={{
        display:             "grid",
        gridTemplateColumns: "repeat(4, 1fr)",
        gap:                 space[4],
        marginBottom:        space[5],
      }}>
        <KPICard
          label="DEC 2025 SPEND"
          value={summary ? fmt.bn(summary.dec_2025_spend_usd) : "—"}
          subtitle="Total portfolio spend"
          delta={summary?.yoy_spend_pct}
          deltaLabel="YoY"
          loading={loading}
          accent={colors.amexBlue}
        />
        <KPICard
          label="TRANSACTIONS"
          value={summary ? fmt.bn(summary.dec_2025_transactions) : "—"}
          subtitle="Dec 2025 transaction volume"
          loading={loading}
          accent={colors.amexGold}
        />
        <KPICard
          label="ACTIVE CUSTOMERS"
          value={summary ? fmt.mn(summary.dec_2025_active_customers) : "—"}
          subtitle="Dec 2025 unique active"
          loading={loading}
          accent={colors.chart[3]}
        />
        <KPICard
          label="NEW MEMBERS"
          value={summary ? fmt.k(summary.dec_2025_new_members) : "—"}
          subtitle="Dec 2025 acquisitions"
          delta={summary?.mom_spend_pct}
          deltaLabel="MoM"
          loading={loading}
          accent={colors.chart[5]}
        />
      </div>

      {/* ── Monthly trend (full width) ── */}
      <div style={{ marginBottom: space[5] }}>
        <ChartContainer
          title="MONTHLY SPEND TREND"
          subtitle="Bars = total spend · line = trend overlay"
          loading={loading}
          error={error}
          height={280}
        >
          <ResponsiveContainer width="100%" height="100%">
            <ComposedChart data={monthlyChart} margin={{ top: 10, right: 16, left: 0, bottom: 0 }}>
              <CartesianGrid stroke={chartTheme.gridColor} strokeDasharray="2 4" vertical={false} />
              <XAxis
                dataKey="label"
                stroke={chartTheme.axisColor}
                tick={{ fontSize: chartTheme.axisFontSize, fontFamily: chartTheme.axisFontFamily, fill: colors.textDim }}
                axisLine={false}
                tickLine={false}
              />
              <YAxis
                tickFormatter={fmt.bn}
                stroke={chartTheme.axisColor}
                tick={{ fontSize: chartTheme.axisFontSize, fontFamily: chartTheme.axisFontFamily, fill: colors.textDim }}
                axisLine={false}
                tickLine={false}
                width={60}
              />
              <Tooltip
                cursor={{ fill: colors.bgCardHover, opacity: 0.4 }}
                content={<DarkTooltip formatter={fmt.bn} />}
              />
              <Bar
                dataKey="total_spend_usd"
                name="Spend"
                fill={colors.amexBlue}
                radius={[3, 3, 0, 0]}
                maxBarSize={80}
              />
              <Line
                type="monotone"
                dataKey="total_spend_usd"
                stroke={colors.amexGold}
                strokeWidth={1.5}
                dot={{ r: 3, fill: colors.amexGold, strokeWidth: 0 }}
                name="Trend"
              />
            </ComposedChart>
          </ResponsiveContainer>
        </ChartContainer>
      </div>

      {/* ── Two-column row: Category stacked · New Members ── */}
      <div style={{
        display:             "grid",
        gridTemplateColumns: "2fr 1fr",
        gap:                 space[4],
      }}>

        <ChartContainer
          title="CATEGORY × MONTH"
          subtitle="Stacked spend by category, three-month view"
          loading={loading}
          error={error}
          height={300}
        >
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={stackedCat} margin={{ top: 10, right: 16, left: 0, bottom: 0 }}>
              <CartesianGrid stroke={chartTheme.gridColor} strokeDasharray="2 4" vertical={false} />
              <XAxis
                dataKey="label"
                stroke={chartTheme.axisColor}
                tick={{ fontSize: chartTheme.axisFontSize, fontFamily: chartTheme.axisFontFamily, fill: colors.textDim }}
                axisLine={false}
                tickLine={false}
              />
              <YAxis
                tickFormatter={fmt.bn}
                stroke={chartTheme.axisColor}
                tick={{ fontSize: chartTheme.axisFontSize, fontFamily: chartTheme.axisFontFamily, fill: colors.textDim }}
                axisLine={false}
                tickLine={false}
                width={60}
              />
              <Tooltip
                cursor={{ fill: colors.bgCardHover, opacity: 0.4 }}
                content={<DarkTooltip formatter={fmt.bn} />}
              />
              <Legend
                wrapperStyle={{ fontSize: 10, fontFamily: fonts.mono, paddingTop: 8 }}
                iconType="square"
                iconSize={8}
              />
              {Object.keys(CAT_COLORS).map(cat => (
                <Bar
                  key={cat}
                  dataKey={cat}
                  stackId="a"
                  fill={CAT_COLORS[cat]}
                  maxBarSize={60}
                />
              ))}
            </BarChart>
          </ResponsiveContainer>
        </ChartContainer>

        <ChartContainer
          title="NEW MEMBERS / MONTH"
          subtitle="Acquisition volume"
          loading={loading}
          error={error}
          height={300}
        >
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={monthlyChart} margin={{ top: 10, right: 16, left: 0, bottom: 0 }}>
              <CartesianGrid stroke={chartTheme.gridColor} strokeDasharray="2 4" vertical={false} />
              <XAxis
                dataKey="label"
                stroke={chartTheme.axisColor}
                tick={{ fontSize: chartTheme.axisFontSize, fontFamily: chartTheme.axisFontFamily, fill: colors.textDim }}
                axisLine={false}
                tickLine={false}
              />
              <YAxis
                tickFormatter={fmt.k}
                stroke={chartTheme.axisColor}
                tick={{ fontSize: chartTheme.axisFontSize, fontFamily: chartTheme.axisFontFamily, fill: colors.textDim }}
                axisLine={false}
                tickLine={false}
                width={50}
              />
              <Tooltip
                cursor={{ fill: colors.bgCardHover, opacity: 0.4 }}
                content={<DarkTooltip formatter={fmt.k} />}
              />
              <Bar
                dataKey="new_members"
                name="New Members"
                fill={colors.amexGold}
                radius={[3, 3, 0, 0]}
                maxBarSize={50}
              />
            </BarChart>
          </ResponsiveContainer>
        </ChartContainer>

      </div>
    </div>
  );
}


// ═══════════════════════════════════════════════════════════════════════════════
// Sub-components (page-local, not exported)
// ═══════════════════════════════════════════════════════════════════════════════

function PageHeader({ title, subtitle }) {
  return (
    <div style={{ marginBottom: space[5] }}>
      <h1 style={{
        fontFamily:    fonts.mono,
        fontSize:      fontSize.lg,
        fontWeight:    fontWeight.bold,
        color:         colors.text,
        letterSpacing: "0.04em",
        marginBottom:  space[1],
      }}>
        {title}
      </h1>
      <div style={{
        fontFamily: fonts.mono,
        fontSize:   fontSize.xs,
        color:      colors.textDim,
      }}>
        {subtitle}
      </div>
    </div>
  );
}


// ═══════════════════════════════════════════════════════════════════════════════
// Helpers
// ═══════════════════════════════════════════════════════════════════════════════

function reshapeCategoryByMonth(rows) {
  const byMonth = {};
  for (const r of rows) {
    if (!byMonth[r.month_key]) {
      byMonth[r.month_key] = {
        month_key: r.month_key,
        label:     MONTH_LABELS[r.month_key] || r.month_key,
      };
    }
    byMonth[r.month_key][r.category] = r.total_spend_usd;
  }

  const order = ["DEC2024", "NOV2025", "DEC2025"];
  return order
    .filter(k => byMonth[k])
    .map(k => byMonth[k]);
}