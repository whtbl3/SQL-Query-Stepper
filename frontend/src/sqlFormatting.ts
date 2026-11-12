import { isolateHistory } from "@codemirror/commands";
import { type EditorView, ViewPlugin, keymap, showPanel } from "@codemirror/view";

/** Keep formatting in the editor's history and load the formatter only on demand. */
export function sqlFormatting(toolbar?: HTMLElement | null) {
  let live = true;
  let busy = false;
  let button: HTMLButtonElement;
  let feedback: HTMLSpanElement;

  async function format(editor: EditorView) {
    const doc = editor.state.doc;
    const source = doc.toString();
    if (busy || !source.trim()) return;
    busy = true;
    button.disabled = true;
    feedback.hidden = true;
    try {
      const { formatSql } = await import("./formatSql");
      // An edit or a different exercise may have arrived during the lazy import.
      if (!live || editor.state.doc !== doc) return;
      const formatted = formatSql(source);
      if (formatted !== source) {
        editor.dispatch({
          changes: { from: 0, to: doc.length, insert: formatted },
          annotations: isolateHistory.of("full"),
          userEvent: "input.format",
        });
      }
      editor.focus();
    } catch {
      if (!live || editor.state.doc !== doc) return;
      feedback.textContent = "Unable to format SQL. Check the syntax and try again.";
      feedback.hidden = false;
      editor.focus();
    } finally {
      busy = false;
      if (live) button.disabled = false;
    }
  }

  function createControls(editor: EditorView) {
    const dom = document.createElement("div");
    dom.className = toolbar ? "sql-format-toolbar sql-format-external" : "sql-format-toolbar";
    button = document.createElement("button");
    button.type = "button";
    button.className = "btn btn-quiet btn-small sql-format-button";
    button.title = "Format SQL (Alt+Shift+F)";
    button.setAttribute("aria-label", "Format SQL");
    button.setAttribute("aria-keyshortcuts", "Alt+Shift+F");
    const icon = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    icon.setAttribute("viewBox", "0 0 20 20");
    icon.setAttribute("width", "16");
    icon.setAttribute("height", "16");
    icon.setAttribute("fill", "none");
    icon.setAttribute("stroke", "currentColor");
    icon.setAttribute("stroke-width", "1.5");
    icon.setAttribute("stroke-linecap", "round");
    icon.setAttribute("stroke-linejoin", "round");
    icon.setAttribute("aria-hidden", "true");
    const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
    path.setAttribute(
      "d",
      "M5 3H4L3 4v4l-1 2 1 2v4l1 1h1M15 3h1l1 1v4l1 2-1 2v4l-1 1h-1M7 6h6M7 10h4M7 14h6",
    );
    icon.append(path);
    button.append(icon);
    button.addEventListener("click", () => void format(editor));
    feedback = document.createElement("span");
    feedback.className = "sql-format-error";
    feedback.setAttribute("role", "status");
    feedback.hidden = true;
    dom.append(button, feedback);
    return {
      dom,
      top: true,
      update(update: { docChanged: boolean }) {
        if (update.docChanged) feedback.hidden = true;
      },
      destroy() {
        live = false;
        dom.remove();
      },
    };
  }

  return [
    keymap.of([
      {
        key: "Alt-Shift-f",
        run: (editor) => {
          void format(editor);
          return true;
        },
      },
    ]),
    toolbar
      ? ViewPlugin.define((editor) => {
          const controls = createControls(editor);
          toolbar.append(controls.dom);
          return controls;
        })
      : showPanel.of(createControls),
  ];
}
