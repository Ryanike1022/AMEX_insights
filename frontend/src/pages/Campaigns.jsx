/**
 * Campaigns.jsx — Placeholder page
 * Wired into routing so the app compiles. Real implementation comes next.
 */

import { colors, fonts, fontSize, fontWeight, space } from "../theme";

export default function Campaigns() {
  return (
    <div style={{ animation: "fadeIn 300ms ease-out" }}>

      {/* ── Page header ── */}
      <div style={{ marginBottom: space[5] }}>
        <h1 style={{
          fontFamily:    fonts.mono,
          fontSize:      fontSize.lg,
          fontWeight:    fontWeight.bold,
          color:         colors.text,
          letterSpacing: "0.04em",
          marginBottom:  space[1],
        }}>
          ACQUISITION CAMPAIGNS
        </h1>
        <div style={{
          fontFamily: fonts.mono,
          fontSize:   fontSize.xs,
          color:      colors.textDim,
        }}>
          Section CMP · Implementation pending
        </div>
      </div>

      {/* ── Empty state ── */}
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
          [ CMP ]
        </div>
        <div style={{
          fontSize: fontSize.sm,
          color:    colors.textMuted,
        }}>
          This page will be built next.
        </div>
        <div style={{
          fontSize:  fontSize.xxs,
          color:     colors.textFaint,
          marginTop: space[2],
        }}>
          Backend endpoints are ready — UI is the only thing missing.
        </div>
      </div>

    </div>
  );
}