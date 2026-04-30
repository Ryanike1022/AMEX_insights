/**
 * main.jsx — Vite entry point
 * Mounts <App /> into #root and loads global styles.
 *
 * This file is created automatically by Vite when scaffolding a React project.
 * Replace the existing main.jsx with this version (or update yours to match).
 */

import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App.jsx";
import "./index.css";

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <App />
  </StrictMode>
);