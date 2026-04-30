/**
 * App.jsx — Root layout shell
 *
 * Layout:
 *   ┌─────────────────────────────────────────────┐
 *   │ ┌──────────┐ ┌──────────────────────────┐  │
 *   │ │          │ │                          │  │
 *   │ │ Sidebar  │ │      Page content        │  │
 *   │ │          │ │      (routes here)       │  │
 *   │ │          │ │                          │  │
 *   │ └──────────┘ └──────────────────────────┘  │
 *   ├─────────────────────────────────────────────┤
 *   │ Status bar (connection · rows · time)       │
 *   └─────────────────────────────────────────────┘
 *
 * Routing handled by react-router-dom.
 * Each page lives in src/pages/ and is a standalone component.
 */

import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";

import Sidebar     from "./components/Sidebar";
import StatusBar   from "./components/StatusBar";

import Overview    from "./pages/Overview";
import Cards       from "./pages/Cards";
import Categories  from "./pages/Categories";
import Segments    from "./pages/Segments";
import Holiday     from "./pages/Holiday";
import Macro       from "./pages/Macro";
import Campaigns   from "./pages/Campaigns";

import { colors, layout } from "./theme";

export default function App() {
  return (
    <BrowserRouter>
      <div style={{
        display:        "grid",
        gridTemplateColumns: `${layout.sidebarWidth} 1fr`,
        gridTemplateRows:    `1fr ${layout.statusBarHeight}`,
        gridTemplateAreas: `
          "sidebar content"
          "statusbar statusbar"
        `,
        height:         "100vh",
        width:          "100vw",
        overflow:       "hidden",
        background:     colors.bg,
        color:          colors.text,
      }}>

        {/* ── Sidebar ── */}
        <div style={{
          gridArea: "sidebar",
          background: colors.bgPanel,
          borderRight: `1px solid ${colors.border}`,
          overflowY: "auto",
        }}>
          <Sidebar />
        </div>

        {/* ── Main content ── */}
        <main style={{
          gridArea: "content",
          overflowY: "auto",
          overflowX: "hidden",
          padding: layout.contentPadding,
        }}>
          <Routes>
            <Route path="/"            element={<Navigate to="/overview" replace />} />
            <Route path="/overview"    element={<Overview />} />
            <Route path="/cards"       element={<Cards />} />
            <Route path="/categories"  element={<Categories />} />
            <Route path="/segments"    element={<Segments />} />
            <Route path="/holiday"     element={<Holiday />} />
            <Route path="/macro"       element={<Macro />} />
            <Route path="/campaigns"   element={<Campaigns />} />
            <Route path="*"            element={<NotFound />} />
          </Routes>
        </main>

        {/* ── Status bar ── */}
        <div style={{
          gridArea: "statusbar",
          background: colors.bgPanel,
          borderTop: `1px solid ${colors.border}`,
        }}>
          <StatusBar />
        </div>

      </div>
    </BrowserRouter>
  );
}

// ── 404 fallback ──────────────────────────────────────────────────────────────
function NotFound() {
  return (
    <div style={{
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      height: "100%",
      color: colors.textMuted,
      fontSize: "14px",
    }}>
      <div style={{ textAlign: "center" }}>
        <div style={{ fontSize: "40px", color: colors.textFaint, marginBottom: "12px" }}>404</div>
        <div>Page not found</div>
      </div>
    </div>
  );
}