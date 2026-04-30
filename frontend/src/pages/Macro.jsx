/**
 * Macro.jsx — Placeholder page
 */

import { colors, fonts, fontSize, fontWeight, space } from "../theme";

export default function Macro() {
  return (
    <div style={{ animation: "fadeIn 300ms ease-out" }}>

      <div style={{ marginBottom: space[5] }}>
        <h1 style={{
          fontFamily:    fonts.mono,
          fontSize:      fontSize.lg,
          fontWeight:    fontWeight.bold,
          color:         colors.text,
          letterSpacing: "0.04em",
          marginBottom:  space[1],
        }}>
          MACRO IMPACT
        </h1>
        <div style={{
          fontFamily: fonts.mono,
          fontSize:   fontSize.xs,
          color:      colors.textDim,
        }}>
          Section MAC · Implementation pending
        </div>
      </div>

      <div style={{
        background:    colors.bgCard,
        border:        `1px dashed ${colors.border}`,
        borderRadius:  "4px",
        padding:       space[8],
        textAlign:     "center",
        fontFamily:    fonts.mono,
      }}>
        <div style={{
          fontSize:      fontSize.xxl,
          fontWeight:    fontWeight.bold,
          color:         colors.textFaint,
          letterSpacing: "0.08em",
          marginBottom:  space[3],
        }}>
          [ MAC ]
        </div>
        <div style={{ fontSize: fontSize.sm, color: colors.textMuted }}>
          This page will be built next.
        </div>
      </div>

    </div>
  );
}