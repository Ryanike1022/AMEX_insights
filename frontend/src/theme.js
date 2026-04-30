/**
 * theme.js — Design system tokens
 * Single source of truth for colors, fonts, spacing.
 * Every component imports from here. Do not hardcode colors anywhere else.
 *
 * Aesthetic: Terminal / finance-pro
 *   - Deep slate background (not pure black — easier on the eyes)
 *   - Monospaced typography (JetBrains Mono) for data
 *   - High contrast, low saturation
 *   - Amex blue and gold as accent colors only
 */

// ── Colors ────────────────────────────────────────────────────────────────────
// Layered grayscale background — darkest at the back, slightly lighter cards
export const colors = {
  // Backgrounds (darkest → lightest)
  bg:           "#0A0E14",    // page background
  bgPanel:      "#11161D",    // sidebar, status bar
  bgCard:       "#161C24",    // primary cards
  bgCardHover:  "#1C242E",    // card hover lift
  bgInput:      "#0D1117",    // inputs, deepest sunken areas

  // Borders (subtle separation, no heavy lines)
  border:       "#1F2630",
  borderActive: "#2A3441",
  borderHover:  "#384455",

  // Text hierarchy
  text:         "#E6EDF3",    // primary text
  textMuted:    "#8B98A9",    // secondary text, labels
  textDim:      "#5A6878",    // tertiary, axis labels
  textFaint:    "#3D4754",    // deemphasized

  // Brand accents (use sparingly)
  amexBlue:     "#3B82F6",    // softer than corporate Amex blue, fits dark theme
  amexBlueDeep: "#1E40AF",
  amexGold:     "#D4A24C",
  amexGoldSoft: "#A88340",

  // Semantic
  positive:     "#3FB950",    // gains, growth
  negative:     "#F85149",    // losses, alerts
  warning:      "#D29922",    // caution

  // Chart palette — distinct hues, all dark-theme friendly
  chart: {
    1: "#3B82F6",   // blue (primary)
    2: "#D4A24C",   // gold
    3: "#3FB950",   // green
    4: "#F85149",   // red
    5: "#A371F7",   // purple
    6: "#FF7B72",   // coral
    7: "#79C0FF",   // sky
  },
};

// ── Typography ────────────────────────────────────────────────────────────────
export const fonts = {
  // JetBrains Mono — loaded via Google Fonts in index.css
  mono:   `"JetBrains Mono", "SF Mono", Menlo, Monaco, Consolas, monospace`,
  // Inter for occasional sans-serif (descriptions, body text)
  sans:   `"Inter", -apple-system, "Segoe UI", system-ui, sans-serif`,
};

export const fontSize = {
  xxs:  "10px",
  xs:   "11px",
  sm:   "12px",
  base: "13px",
  md:   "14px",
  lg:   "16px",
  xl:   "20px",
  xxl:  "28px",
  display: "40px",
};

export const fontWeight = {
  regular: 400,
  medium:  500,
  semi:    600,
  bold:    700,
};

// ── Spacing — 4px base scale ─────────────────────────────────────────────────
export const space = {
  px:  "1px",
  0:   "0",
  1:   "4px",
  2:   "8px",
  3:   "12px",
  4:   "16px",
  5:   "20px",
  6:   "24px",
  7:   "32px",
  8:   "40px",
  9:   "48px",
  10:  "64px",
};

// ── Borders / radius ──────────────────────────────────────────────────────────
export const radius = {
  none: "0",
  sm:   "3px",
  md:   "4px",
  lg:   "6px",
  xl:   "8px",
};

// ── Shadows — very subtle, dark theme appropriate ─────────────────────────────
export const shadow = {
  none:  "none",
  sm:    "0 1px 2px rgba(0,0,0,0.4)",
  md:    "0 4px 12px rgba(0,0,0,0.35)",
  lg:    "0 8px 24px rgba(0,0,0,0.45)",
  glow:  "0 0 0 1px rgba(59,130,246,0.4)",   // focus ring (amex blue)
};

// ── Transitions — subtle motion only ─────────────────────────────────────────
export const transition = {
  fast:    "150ms cubic-bezier(0.4, 0, 0.2, 1)",
  base:    "200ms cubic-bezier(0.4, 0, 0.2, 1)",
  slow:    "300ms cubic-bezier(0.4, 0, 0.2, 1)",
};

// ── Layout dimensions ────────────────────────────────────────────────────────
export const layout = {
  sidebarWidth:   "240px",
  statusBarHeight:"28px",
  contentPadding: space[6],
  cardPadding:    space[5],
};

// ── Z-index scale ────────────────────────────────────────────────────────────
export const zIndex = {
  base:    1,
  raised:  10,
  sidebar: 100,
  overlay: 1000,
  toast:   2000,
};

// ── Single default export for convenience ─────────────────────────────────────
const theme = {
  colors,
  fonts,
  fontSize,
  fontWeight,
  space,
  radius,
  shadow,
  transition,
  layout,
  zIndex,
};

export default theme;