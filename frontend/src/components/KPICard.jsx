/**
 * KPICard.jsx — Reusable metric card
 *
 * Layout:
 *   ┌──────────────────────────────────┐
 *   │ TOTAL SPEND          [▲ +19.6%]  │ ← label (top-left), delta badge (top-right)
 *   │                                  │
 *   │ $111.93B                         │ ← primary value (large mono numerals)
 *   │ Dec 2025                         │ ← subtitle / context
 *   │                                  │
 *   │ ─────────────────                │ ← optional sparkline area
 *   └──────────────────────────────────┘
 *
 * Props:
 *   label     — string  — top-left label (uppercase recommended)
 *   value     — string  — main metric (e.g. "$111.93B")
 *   subtitle  — string  — optional context line under the value
 *   delta     — number  — optional % change (positive shows green ▲, negative red ▼)
 *   deltaLabel— string  — optional override for delta context (e.g. "YoY", "MoM")
 *   accent    — string  — optional left-edge color (default Amex blue)
 *   loading   — bool    — shows skeleton state if true
 *
 * Examples:
 *   <KPICard label="TOTAL SPEND" value="$111.93B" subtitle="Dec 2025" delta={19.63} deltaLabel="YoY" />
 *   <KPICard label="ACTIVE CUSTOMERS" value="216.5M" subtitle="Dec 2025" loading={isLoading} />
 */

import { useState } from "react";
import { colors, fonts, fontSize, fontWeight, space, radius, transition, shadow } from "../theme";

export default function KPICard({
  label,
  value,
  subtitle,
  delta,
  deltaLabel = "",
  accent     = colors.amexBlue,
  loading    = false,
}) {
  const [hovered, setHovered] = useState(false);

  // ── Skeleton loading state ─────────────────────────────────────────────────
  if (loading) {
    return (
      <div style={cardBaseStyle(accent, false)}>
        <div style={{ ...skeletonLineStyle, width: "60%" }} />
        <div style={{ ...skeletonLineStyle, width: "80%", height: "28px", marginTop: space[3] }} />
        <div style={{ ...skeletonLineStyle, width: "40%", height: "10px", marginTop: space[2] }} />
      </div>
    );
  }

  return (
    <div
      style={cardBaseStyle(accent, hovered)}
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => setHovered(false)}
    >

      {/* ── Top row: label + delta badge ── */}
      <div style={{
        display:        "flex",
        justifyContent: "space-between",
        alignItems:     "center",
        marginBottom:   space[3],
      }}>
        <span style={{
          fontFamily:    fonts.mono,
          fontSize:      fontSize.xxs,
          fontWeight:    fontWeight.semi,
          color:         colors.textDim,
          letterSpacing: "0.12em",
          textTransform: "uppercase",
        }}>
          {label}
        </span>

        {delta !== undefined && delta !== null && (
          <DeltaBadge value={delta} label={deltaLabel} />
        )}
      </div>

      {/* ── Primary value ── */}
      <div style={{
        fontFamily:     fonts.mono,
        fontSize:       fontSize.xxl,
        fontWeight:     fontWeight.bold,
        color:          colors.text,
        letterSpacing:  "-0.02em",
        lineHeight:     1.1,
        fontVariantNumeric: "tabular-nums",
      }}>
        {value}
      </div>

      {/* ── Subtitle ── */}
      {subtitle && (
        <div style={{
          fontFamily: fonts.mono,
          fontSize:   fontSize.xs,
          color:      colors.textMuted,
          marginTop:  space[2],
        }}>
          {subtitle}
        </div>
      )}
    </div>
  );
}


// ═══════════════════════════════════════════════════════════════════════════════
// Sub-components
// ═══════════════════════════════════════════════════════════════════════════════

function DeltaBadge({ value, label }) {
  const isPositive = value >= 0;
  const color      = isPositive ? colors.positive : colors.negative;
  const arrow      = isPositive ? "▲" : "▼";
  const sign       = isPositive ? "+" : "";

  return (
    <span style={{
      display:       "inline-flex",
      alignItems:    "center",
      gap:           "4px",
      padding:       `2px ${space[2]}`,
      background:    `${color}15`,                          // 15 = ~8% opacity
      border:        `1px solid ${color}30`,                // 30 = ~19% opacity
      borderRadius:  radius.sm,
      fontFamily:    fonts.mono,
      fontSize:      fontSize.xxs,
      fontWeight:    fontWeight.semi,
      color:         color,
      letterSpacing: "0.04em",
      whiteSpace:    "nowrap",
      fontVariantNumeric: "tabular-nums",
    }}>
      <span style={{ fontSize: "8px" }}>{arrow}</span>
      <span>{sign}{Math.abs(value).toFixed(2)}%</span>
      {label && <span style={{ color: colors.textDim, marginLeft: "2px" }}>{label}</span>}
    </span>
  );
}


// ═══════════════════════════════════════════════════════════════════════════════
// Style helpers
// ═══════════════════════════════════════════════════════════════════════════════

function cardBaseStyle(accent, hovered) {
  return {
    position:      "relative",
    display:       "flex",
    flexDirection: "column",
    background:    hovered ? colors.bgCardHover : colors.bgCard,
    border:        `1px solid ${hovered ? colors.borderHover : colors.border}`,
    borderRadius:  radius.md,
    padding:       space[5],
    minHeight:     "120px",
    overflow:      "hidden",
    transition:    `background ${transition.base}, border-color ${transition.base}, transform ${transition.base}`,
    transform:     hovered ? "translateY(-1px)" : "translateY(0)",
    boxShadow:     hovered ? shadow.md : shadow.sm,
    cursor:        "default",

    // Left accent bar (terminal aesthetic)
    borderLeft:    `2px solid ${accent}`,
  };
}

const skeletonLineStyle = {
  background:    colors.bgInput,
  borderRadius:  radius.sm,
  height:        "12px",
  width:         "100%",
  animation:     "pulse 1.5s ease-in-out infinite",
};