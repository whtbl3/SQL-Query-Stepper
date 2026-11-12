import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { Shell } from "./Shell";
import "./styles.css";
import "./learn/warm-preview.css";
import "./learn/datacravio.css";
import "./learn/theme.css";
import "./learn/code-surface.css";
import { applyTheme, readTheme } from "./theme";

applyTheme(readTheme(), false);

const root = document.getElementById("root");
if (root) {
  createRoot(root).render(
    <StrictMode>
      <Shell />
    </StrictMode>,
  );
}
