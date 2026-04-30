/**
 * Sidebar.jsx — Left navigation
 *
 * Layout:
 *   ┌─────────────────────────┐
 *   │ AMEX · INTEL            │ ← brand mark with blue dot
 *   │ Dec 2025 · v1.0         │ ← subtitle
 *   ├─────────────────────────┤
 *   │ ANALYTICS               │ ← group label
 *   │  OVR  Overview          │ ← active state has left bar + blue dot
 *   │  CRD  Cards             │
 *   │  CAT  Categories        │
 *   │  SEG  Segments          │
 *   │                         │
 *   │ STORYLINES              │
 *   │  HOL  Holiday Season    │
 *   │  MAC  Macro Impact      │
 *   │  CMP  Campaigns         │
 *   ├─────────────────────────┤
 *   │ SYNTHETIC · 37,296 ROWS │
 *   └─────────────────────────┘
 */

import { NavLink } from "react-router-dom";
import { colors, fonts, fontSize, fontWeight, space, transition } from "../theme";

// ── Nav structure ─────────────────────────────────────────────────────────────
const NAV_GROUPS = [
  {
    label: "ANALYTICS",
    items: [
      { to: "/overview",   label: "Overview",       code: "OVR" },
      { to: "/cards",      label: "Cards",          code: "CRD" },
      { to: "/categories", label: "Categories",     code: "CAT" },
      { to: "/segments",   label: "Segments",       code: "SEG" },
    ],
  },
  {
    label: "STORYLINES",
    items: [
      { to: "/holiday",    label: "Holiday Season", code: "HOL" },
      { to: "/macro",      label: "Macro Impact",   code: "MAC" },
      { to: "/campaigns",  label: "Campaigns",      code: "CMP" },
    ],
  },
];


export default function Sidebar() {
  return (
    <nav style={{
      display:        "flex",
      flexDirection:  "column",
      height:         "100%",
      padding:        `${space[5]} 0`,
    }}>

      {/* ── Brand header ── */}
      <div style={{
        padding:      `0 ${space[5]} ${space[5]}`,
        borderBottom: `1px solid ${colors.border}`,
        marginBottom: space[4],
      }}>
        <div style={{
          fontFamily:    fonts.mono,
          fontSize:      fontSize.md,
          fontWeight:    fontWeight.bold,
          color:         colors.text,
          letterSpacing: "0.02em",
          display:       "flex",
          alignItems:    "center",
          gap:           space[2],
        }}>
          <span style={{
            display:      "inline-block",
            width:        space[3],
            height:       space[3],
            background:   colors.amexBlue,
            borderRadius: "2px",
          }} />
          AMEX · INTEL
        </div>
        <div style={{
          fontFamily:    fonts.mono,
          fontSize:      fontSize.xxs,
          color:         colors.textDim,
          marginTop:     space[1],
          letterSpacing: "0.08em",
          textTransform: "uppercase",
        }}>
          Portfolio · Dec 2025 · v1.0
        </div>
      </div>

      {/* ── Nav groups ── */}
      <div style={{ flex: 1, overflowY: "auto" }}>
        {NAV_GROUPS.map(group => (
          <div key={group.label} style={{ marginBottom: space[5] }}>

            {/* Group label */}
            <div style={{
              padding:       `0 ${space[5]} ${space[2]}`,
              fontFamily:    fonts.mono,
              fontSize:      fontSize.xxs,
              fontWeight:    fontWeight.semi,
              color:         colors.textDim,
              letterSpacing: "0.12em",
            }}>
              {group.label}
            </div>

            {/* Nav items */}
            {group.items.map(item => (
              <NavLink
                key={item.to}
                to={item.to}
                style={({ isActive }) => navItemStyle(isActive)}
              >
                {({ isActive }) => (
                  <>
                    {/* Active indicator bar (left edge) */}
                    <span style={{
                      position:   "absolute",
                      left:       0,
                      top:        0,
                      bottom:     0,
                      width:      "2px",
                      background: isActive ? colors.amexBlue : "transparent",
                      transition: `background ${transition.fast}`,
                    }} />

                    {/* Section code (e.g. "OVR") */}
                    <span style={{
                      fontFamily:    fonts.mono,
                      fontSize:      fontSize.xxs,
                      color:         isActive ? colors.amexBlue : colors.textFaint,
                      width:         "32px",
                      flexShrink:    0,
                      letterSpacing: "0.06em",
                    }}>
                      {item.code}
                    </span>

                    {/* Label */}
                    <span style={{
                      flex:       1,
                      color:      isActive ? colors.text : colors.textMuted,
                      fontWeight: isActive ? fontWeight.semi : fontWeight.regular,
                    }}>
                      {item.label}
                    </span>

                    {/* Active dot */}
                    {isActive && (
                      <span style={{
                        width:        "4px",
                        height:       "4px",
                        borderRadius: "50%",
                        background:   colors.amexBlue,
                        boxShadow:    `0 0 6px ${colors.amexBlue}`,
                      }} />
                    )}
                  </>
                )}
              </NavLink>
            ))}
          </div>
        ))}
      </div>

      {/* ── Footer ── */}
      <div style={{
        padding:        `${space[3]} ${space[5]}`,
        borderTop:      `1px solid ${colors.border}`,
        fontFamily:     fonts.mono,
        fontSize:       fontSize.xxs,
        color:          colors.textFaint,
        display:        "flex",
        justifyContent: "space-between",
      }}>
        <span>SYNTHETIC</span>
        <span>·</span>
        <span>37,296 ROWS</span>
      </div>
    </nav>
  );
}


// ── NavLink style helper (active state) ──────────────────────────────────────
function navItemStyle(isActive) {
  return {
    position:       "relative",
    display:        "flex",
    alignItems:     "center",
    gap:            space[3],
    padding:        `${space[2]} ${space[5]}`,
    fontFamily:     "inherit",
    fontSize:       fontSize.sm,
    textDecoration: "none",
    background:     isActive ? colors.bgCard : "transparent",
    transition:     `background ${transition.fast}, color ${transition.fast}`,
    cursor:         "pointer",
  };
}