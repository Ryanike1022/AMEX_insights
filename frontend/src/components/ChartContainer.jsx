/**
 * ChartContainer.jsx — Reusable wrapper for any chart or visual
 *
 * NOTE: This file ONLY exports the component (default export).
 * Helper constants and the DarkTooltip live in separate files now to keep
 * Vite's React Fast Refresh happy.
 */

import { useState } from "react";
import { colors, fonts, fontSize, fontWeight, space, radius, transition, shadow } from "../theme";

export default function ChartContainer({
  title,
  subtitle,
  action,
  children,
  loading = false,
  error   = null,
  height  = 280,
  span    = 1,
}) {
  const [hovered, setHovered] = useState(false);

  return (
    <div
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => setHovered(false)}
      style={{
        gridColumn:    span === 2 ? "span 2" : "span 1",
        background:    colors.bgCard,
        border:        `1px solid ${hovered ? colors.borderHover : colors.border}`,
        borderRadius:  radius.md,
        overflow:      "hidden",
        transition:    `border-color ${transition.base}, box-shadow ${transition.base}`,
        boxShadow:     hovered ? shadow.md : shadow.sm,
        display:       "flex",
        flexDirection: "column",
      }}
    >

      {/* ── Title bar ── */}
      <div style={{
        display:        "flex",
        alignItems:     "center",
        justifyContent: "space-between",
        padding:        `${space[3]} ${space[5]}`,
        borderBottom:   `1px solid ${colors.border}`,
        background:     colors.bgPanel,
      }}>
        <div style={{ display: "flex", flexDirection: "column", gap: "2px" }}>
          <div style={{
            display:        "flex",
            alignItems:     "center",
            gap:            space[2],
            fontFamily:     fonts.mono,
            fontSize:       fontSize.xs,
            fontWeight:     fontWeight.semi,
            color:          colors.text,
            letterSpacing:  "0.08em",
            textTransform:  "uppercase",
          }}>
            <span style={{ color: colors.amexBlue, fontSize: "8px" }}>▸</span>
            <span>{title}</span>
          </div>

          {subtitle && (
            <div style={{
              fontFamily: fonts.mono,
              fontSize:   fontSize.xxs,
              color:      colors.textDim,
              marginLeft: "16px",
            }}>
              {subtitle}
            </div>
          )}
        </div>

        {action && (
          <div style={{ display: "flex", alignItems: "center", gap: space[2] }}>
            {action}
          </div>
        )}
      </div>

      {/* ── Chart body ── */}
      <div style={{
        position: "relative",
        height:   `${height}px`,
        padding:  space[4],
        flex:     1,
      }}>
        {loading && <LoadingSkeleton height={height} />}
        {error   && <ErrorState message={error} />}
        {!loading && !error && children}
      </div>

    </div>
  );
}


// ═══════════════════════════════════════════════════════════════════════════════
// Internal sub-components (not exported — keeps fast refresh happy)
// ═══════════════════════════════════════════════════════════════════════════════

function LoadingSkeleton({ height }) {
  return (
    <div style={{
      position:   "absolute",
      inset:      0,
      padding:    space[5],
      display:    "flex",
      alignItems: "flex-end",
      gap:        space[2],
    }}>
      {[0.3, 0.6, 0.4, 0.8, 0.5, 0.9, 0.7].map((h, i) => (
        <div key={i} style={{
          flex:         1,
          height:       `${h * (height - 60)}px`,
          background:   colors.bgInput,
          borderRadius: radius.sm,
          opacity:      0.6,
          animation:    `pulse 1.5s ease-in-out ${i * 0.1}s infinite`,
        }} />
      ))}
    </div>
  );
}

function ErrorState({ message }) {
  return (
    <div style={{
      position:       "absolute",
      inset:          0,
      display:        "flex",
      alignItems:     "center",
      justifyContent: "center",
      flexDirection:  "column",
      gap:            space[2],
      color:          colors.negative,
      fontFamily:     fonts.mono,
      fontSize:       fontSize.xs,
    }}>
      <div style={{ fontSize: fontSize.lg, color: colors.negative, opacity: 0.8 }}>⚠</div>
      <div style={{ color: colors.textMuted, textAlign: "center", maxWidth: "300px" }}>
        {message}
      </div>
    </div>
  );
}