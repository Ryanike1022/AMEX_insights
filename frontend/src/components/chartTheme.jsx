/**
 * chartTheme.jsx — Shared chart styling constants + DarkTooltip helper
 */

import { colors, fonts, fontSize, fontWeight, space, radius } from "../theme";

export const chartTheme = {
  axisColor:      colors.textDim,
  gridColor:      colors.border,
  axisFontSize:   10,
  axisFontFamily: fonts.mono,
  tooltipBg:      colors.bgCard,
  tooltipBorder:  colors.borderActive,
  tooltipText:    colors.text,
};

export function DarkTooltip({ active, payload, label, formatter }) {
  if (!active || !payload?.length) return null;

  return (
    <div style={{
      background:    colors.bgCard,
      border:        `1px solid ${colors.borderActive}`,
      borderRadius:  radius.sm,
      padding:       `${space[2]} ${space[3]}`,
      fontFamily:    fonts.mono,
      fontSize:      fontSize.xs,
      boxShadow:     "0 4px 12px rgba(0,0,0,0.4)",
      minWidth:      "140px",
    }}>
      {label && (
        <div style={{
          color:         colors.text,
          fontWeight:    fontWeight.semi,
          marginBottom:  space[1],
          letterSpacing: "0.04em",
        }}>
          {label}
        </div>
      )}
      {payload.map((p, i) => (
        <div key={i} style={{
          display:        "flex",
          justifyContent: "space-between",
          gap:            space[3],
          color:          colors.textMuted,
          padding:        "2px 0",
        }}>
          <span style={{ display: "flex", alignItems: "center", gap: "6px" }}>
            <span style={{
              width:        "8px",
              height:       "8px",
              background:   p.color || p.fill,
              borderRadius: "1px",
            }} />
            {p.name}
          </span>
          <span style={{ color: colors.text, fontWeight: fontWeight.semi }}>
            {formatter ? formatter(p.value) : p.value.toLocaleString()}
          </span>
        </div>
      ))}
    </div>
  );
}