import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { Shell } from "./Shell";
import { AppError } from "./learn/ScreenError";
import "./styles.css";
import "./learn/warm-preview.css";
import "./learn/datacravio.css";
import "./learn/theme.css";
import "./learn/code-surface.css";
import "./learn/motion.css";
import "./learn/level.css";
import "./learn/verdict.css";
import "./learn/lesson-layout.css";
import "./learn/midnight.css";
import { installPerfMonitor } from "./learn/perf";
import { applyTheme, readTheme } from "./theme";

applyTheme(readTheme(), false);
installPerfMonitor();

/** The stylesheet loads beside the splash (vite.config.ts); the app waits for it, so it is
 *  never drawn unstyled. A sheet that fails to load does not hold the app back. */
function stylesReady(): Promise<unknown> {
  const sheets = [...document.querySelectorAll<HTMLLinkElement>("link[data-app-css]")];
  return Promise.all(
    sheets.map((link) =>
      link.media === "all"
        ? null
        : new Promise((done) => {
            link.addEventListener("load", done, { once: true });
            link.addEventListener("error", done, { once: true });
          }),
    ),
  );
}

const root = document.getElementById("root");
if (root) {
  void stylesReady().then(() =>
    createRoot(root).render(
      <StrictMode>
        <AppError>
          <Shell />
        </AppError>
      </StrictMode>,
    ),
  );
}
