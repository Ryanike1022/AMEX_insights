/**
 * StatusBar.jsx — Bottom status strip
 */

import { useEffect, useState } from "react";
import { api } from "../api/client";
import { colors, fonts, fontSize, fontWeight, space, transition } from "../theme";

const POLL_INTERVAL_MS = 10_000;

export default function StatusBar() {
  const [health, setHealth] = useState({ status: "checking", rows: null });
  const [now,    setNow]    = useState(new Date());

  // Poll backend health every 10s
  useEffect(() => {
    let cancelled = false;

    const check = async () => {
      try {
        const data = await api.health();
        if (cancelled) return;
        setHealth({
          status: data.status === "ok" ? "connected" : "error",
          rows:   data.rows_loaded ?? null,
        });
      } catch {
        if (cancelled) return;
        setHealth({ status: "disconnected", rows: null });
      }
    };

    check();
    const id = setInterval(check, POLL_INTERVAL_MS);
    return () => { cancelled = true; clearInterval(id); };
  }, []);

  // Tick clock every second
  useEffect(() => {
    const id = setInterval(() => setNow(new Date()), 1000);
    return () => clearInterval(id);
  }, []);

  return (
    <div style={{
      display:        "flex",
      alignItems:     "center",
      justifyContent: "space-between",
      height:         "100%",
      padding:        `0 ${space[5]}`,
      fontFamily:     fonts.mono,
      fontSize:       fontSize.xxs,
      color:          colors.textDim,
      letterSpacing:  "0.06em",
    }}>

      {/* ── Left: connection + rows ── */}
      <div style={{ display: "flex", alignItems: "center", gap: space[4] }}>
        <ConnectionIndicator status={health.status} />

        {health.rows !== null && (
          <>
            <Divider />
            <span>
              <span style={{ color: colors.textFaint }}>ROWS </span>
              <span style={{ color: colors.textMuted, fontWeight: fontWeight.semi }}>
                {health.rows.toLocaleString()}
              </span>
            </span>
          </>
        )}

        <Divider />
        <span>
          <span style={{ color: colors.textFaint }}>API </span>
          <span style={{ color: colors.textMuted }}>localhost:8000</span>
        </span>
      </div>

      {/* ── Center: clock ── */}
      <div style={{ color: colors.textMuted, fontWeight: fontWeight.medium }}>
        {formatClock(now)}
      </div>

      {/* ── Right: env + version ── */}
      <div style={{ display: "flex", alignItems: "center", gap: space[4] }}>
        <span>
          <span style={{ color: colors.textFaint }}>ENV </span>
          <span style={{ color: colors.amexGold, fontWeight: fontWeight.semi }}>DEV</span>
        </span>
        <Divider />
        <span style={{ color: colors.textFaint }}>v1.0.0</span>
      </div>
    </div>
  );
}


// ═══════════════════════════════════════════════════════════════════════════════
// Sub-components
// ═══════════════════════════════════════════════════════════════════════════════

function ConnectionIndicator({ status }) {
  const config = {
    checking:     { dot: colors.warning,  label: "CHECKING",     glow: false },
    connected:    { dot: colors.positive, label: "CONNECTED",    glow: true  },
    disconnected: { dot: colors.negative, label: "DISCONNECTED", glow: true  },
    error:        { dot: colors.negative, label: "ERROR",        glow: true  },
  }[status] || { dot: colors.textFaint, label: "UNKNOWN", glow: false };

  return (
    <div style={{ display: "flex", alignItems: "center", gap: space[2] }}>
      <span style={{
        width:        "6px",
        height:       "6px",
        borderRadius: "50%",
        background:   config.dot,
        boxShadow:    config.glow ? `0 0 6px ${config.dot}` : "none",
        transition:   `all ${transition.base}`,
      }} />
      <span style={{
        color:      status === "connected" ? colors.textMuted : config.dot,
        fontWeight: fontWeight.semi,
      }}>
        {config.label}
      </span>
    </div>
  );
}

function Divider() {
  return <span style={{ color: colors.textFaint, opacity: 0.5 }}>·</span>;
}

function formatClock(date) {
  const day  = date.toLocaleDateString("en-US", { weekday: "short" }).toUpperCase();
  const time = date.toISOString().substring(11, 19);
  return `${day} ${time} UTC`;
}