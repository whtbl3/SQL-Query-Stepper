import { sql } from "@codemirror/lang-sql";
import { HighlightStyle, syntaxHighlighting } from "@codemirror/language";
import { EditorState, Prec, StateEffect, StateField } from "@codemirror/state";
import {
  Decoration,
  type DecorationSet,
  EditorView,
  WidgetType,
  keymap,
  lineNumbers,
} from "@codemirror/view";
import { tags } from "@lezer/highlight";
import { basicSetup } from "codemirror";
import { type CSSProperties, useEffect, useRef } from "react";
import type { Highlight } from "./api";
import { type Badge, editorMarks, toUtf16 } from "./highlight";
import { t } from "./lang";
import { codePoints } from "./sqlTarget";

// Colours come from CSS variables, so the editor follows the light/dark theme.
const syntaxStyle = HighlightStyle.define([
  {
    tag: tags.keyword,
    color: "var(--syntax-keyword)",
    fontWeight: "600",
  },
  { tag: [tags.string, tags.special(tags.string)], color: "var(--syntax-string)" },
  { tag: [tags.number, tags.bool, tags.null], color: "var(--syntax-number)" },
  { tag: [tags.operator, tags.punctuation], color: "var(--syntax-punct)" },
  { tag: [tags.comment, tags.lineComment, tags.blockComment], color: "var(--muted)" },
  { tag: [tags.function(tags.variableName), tags.standard(tags.name)], color: "var(--syntax-fn)" },
]);

// Line numbers are off by default in an editable editor; the gutter is only hidden, so
// folding and the active-line logic of basicSetup stay as they were.
const hiddenGutters = EditorView.theme({ ".cm-gutters": { display: "none" } });

const editorTheme = EditorView.theme({
  "&": { backgroundColor: "transparent", color: "var(--text)", fontSize: "16.5px" },
  ".cm-content": { fontFamily: "var(--font-mono)", padding: "12px 0", caretColor: "var(--text)" },
  ".cm-gutters": {
    backgroundColor: "transparent",
    color: "var(--faint)",
    border: "none",
    fontFamily: "var(--font-mono)",
  },
  ".cm-activeLine, .cm-activeLineGutter": { backgroundColor: "var(--active-line)" },
  "&.cm-focused": { outline: "none" },
  ".cm-selectionBackground, &.cm-focused .cm-selectionBackground, ::selection": {
    backgroundColor: "var(--selection) !important",
  },
  ".cm-cursor": { borderLeftColor: "var(--text)" },
  ".cm-matchingBracket": { backgroundColor: "var(--selection)", outline: "none" },
  ".cm-tooltip": {
    backgroundColor: "var(--raised)",
    border: "1px solid var(--border)",
    color: "var(--text)",
  },
});

// The current step's part of the query (spec 012), drawn as mark decorations.
const setMarks = StateEffect.define<DecorationSet>();
const stepMarks = StateField.define<DecorationSet>({
  create: () => Decoration.none,
  update(marks, tr) {
    for (const e of tr.effects) if (e.is(setMarks)) return e.value;
    return marks.map(tr.changes);
  },
  provide: (field) => EditorView.decorations.from(field),
});

// Execution order (spec 026): a numbered badge before each step's part. The badges are
// widgets, not text, so copying the query copies no numbers.
class OrderBadge extends WidgetType {
  constructor(
    readonly badge: Badge,
    readonly current: boolean,
    readonly go: (step: number) => void,
  ) {
    super();
  }

  eq(other: OrderBadge) {
    return (
      other.current === this.current &&
      other.badge.colorVar === this.badge.colorVar &&
      other.badge.steps.join() === this.badge.steps.join()
    );
  }

  toDOM() {
    const dom = document.createElement("button");
    dom.type = "button";
    dom.className = this.current ? "cm-order-badge current" : "cm-order-badge";
    dom.style.setProperty("--clause", `var(${this.badge.colorVar})`);
    const numbers = this.badge.steps.map((i) => i + 1);
    dom.textContent = numbers.join("·");
    dom.title = t(`Chạy ở bước ${numbers.join(" và ")}`, `Runs at step ${numbers.join(" and ")}`);
    dom.setAttribute("aria-label", t(`Đến bước ${numbers[0]}`, `Go to step ${numbers[0]}`));
    dom.addEventListener("mousedown", (e) => e.preventDefault());
    dom.addEventListener("click", () => this.go(this.badge.steps[0]));
    return dom;
  }
}

const setBadges = StateEffect.define<DecorationSet>();
const orderBadges = StateField.define<DecorationSet>({
  create: () => Decoration.none,
  update(badges, tr) {
    for (const e of tr.effects) if (e.is(setBadges)) return e.value;
    // The numbers belong to the text that ran: an edit takes them away.
    return tr.docChanged ? Decoration.none : badges;
  },
  provide: (field) => EditorView.decorations.from(field),
});

// The step under the pointer (spec 013): its part lit (no tooltip: it covered the text).
interface Pointed {
  from: number;
  to: number;
  at: number;
  label: string;
}
const setPointed = StateEffect.define<Pointed | null>();
const pointedStep = StateField.define<Pointed | null>({
  create: () => null,
  update(value, tr) {
    for (const e of tr.effects) if (e.is(setPointed)) return e.value;
    return tr.docChanged ? null : value;
  },
  provide: (field) =>
    EditorView.decorations.from(field, (p) =>
      p
        ? Decoration.set([Decoration.mark({ class: "cm-step-pointed" }).range(p.from, p.to)])
        : Decoration.none,
    ),
});

/** A step a place in the query belongs to: its label and its part (code points). */
export interface Pick {
  label: string;
  span: number[];
}

interface Props {
  initialValue: string;
  /** The text to show; when it differs from the editor's (an example was chosen), the
   *  editor takes it. */
  value?: string;
  onChange?: (value: string) => void;
  onRun?: () => void;
  readOnly?: boolean;
  /** The current step's spans of the query; null when the text is not the one that ran. */
  highlight?: Highlight | null;
  /** CSS custom property holding the current step's clause colour. */
  colorVar?: string;
  /** The step at a code-point offset of the text, while the text is the one that ran. */
  pick?: (offset: number) => Pick | null;
  /** A click at a code-point offset (not a drag that selects text). */
  onPick?: (offset: number) => void;
  /** Execution order badges (spec 026), the current step, and a badge's click. */
  badges?: Badge[];
  current?: number;
  onBadge?: (step: number) => void;
  /** Show the line-number gutter (the run-order badges are a separate, default-off switch). */
  lineNumbers?: boolean;
}

export function SqlEditor({
  initialValue,
  value,
  onChange,
  onRun,
  readOnly = false,
  highlight,
  colorVar,
  pick,
  onPick,
  badges,
  current,
  onBadge,
  lineNumbers: showLines = true,
}: Props) {
  const host = useRef<HTMLDivElement>(null);
  const view = useRef<EditorView | null>(null);
  // Keep the latest callbacks without recreating the editor.
  const callbacks = useRef({ onChange, onRun, pick, onPick, onBadge });
  callbacks.current = { onChange, onRun, pick, onPick, onBadge };
  const initial = useRef(initialValue);

  useEffect(() => {
    if (!host.current) return;
    const editor = new EditorView({
      parent: host.current,
      doc: initial.current,
      extensions: [
        Prec.highest(
          keymap.of([
            {
              key: "Mod-Enter",
              run: () => {
                const run = callbacks.current.onRun;
                if (!run) return false;
                run();
                return true;
              },
            },
          ]),
        ),
        readOnly ? lineNumbers() : basicSetup,
        ...(readOnly || showLines ? [] : [hiddenGutters]),
        EditorState.readOnly.of(readOnly),
        EditorView.editable.of(!readOnly),
        sql(),
        syntaxHighlighting(syntaxStyle),
        stepMarks,
        orderBadges,
        pointedStep,
        EditorView.domEventHandlers({
          mousemove(e, v) {
            const at = v.posAtCoords({ x: e.clientX, y: e.clientY });
            const text = v.state.doc.toString();
            const found = at !== null ? callbacks.current.pick?.(codePoints(text, at)) : null;
            const [from, to] = found ? toUtf16(text, found.span) : [0, 0];
            const was = v.state.field(pointedStep);
            const same = was && found && was.from === from && was.to === to;
            if (!same && (was || found)) {
              const next = found && at !== null ? { from, to, at, label: found.label } : null;
              v.dispatch({ effects: setPointed.of(next) });
            }
            return false;
          },
          mouseleave(_, v) {
            if (v.state.field(pointedStep)) v.dispatch({ effects: setPointed.of(null) });
            return false;
          },
          click(e, v) {
            // A drag that selects text is not a pick; the click still places the cursor.
            if (!v.state.selection.main.empty) return false;
            const at = v.posAtCoords({ x: e.clientX, y: e.clientY });
            if (at !== null) callbacks.current.onPick?.(codePoints(v.state.doc.toString(), at));
            return false;
          },
        }),
        editorTheme,
        EditorView.lineWrapping,
        EditorView.contentAttributes.of({
          "aria-label": "SQL query",
          "aria-readonly": String(readOnly),
        }),
        EditorView.updateListener.of((update) => {
          if (update.docChanged) callbacks.current.onChange?.(update.state.doc.toString());
        }),
      ],
    });
    view.current = editor;
    return () => {
      editor.destroy();
      view.current = null;
    };
  }, [readOnly, showLines]);

  // Take a text set from outside (an example query); typing never gets here, because
  // the parent's value then already equals the editor's text.
  useEffect(() => {
    const editor = view.current;
    if (!editor || value === undefined || value === editor.state.doc.toString()) return;
    editor.dispatch({ changes: { from: 0, to: editor.state.doc.length, insert: value } });
  }, [value]);

  // Draw the step's marks and bring its part into view.
  useEffect(() => {
    const editor = view.current;
    if (!editor) return;
    const marks = editorMarks(editor.state.doc.toString(), highlight);
    const set = Decoration.set(
      marks.map((m) => Decoration.mark({ class: m.className }).range(m.from, m.to)),
      true,
    );
    const target = marks.find((m) => m.className === "cm-step-main") ?? marks.at(-1);
    editor.dispatch({
      effects: [
        setMarks.of(set),
        ...(target && !readOnly ? [EditorView.scrollIntoView(target.from, { y: "nearest" })] : []),
      ],
    });
    if (readOnly && target) {
      editor.requestMeasure({
        read: () => {
          const line = editor.coordsAtPos(target.from);
          const box = host.current?.getBoundingClientRect();
          if (!line || !box) return 0;
          if (line.top < box.top) return line.top - box.top - 8;
          return line.bottom > box.bottom ? line.bottom - box.bottom + 8 : 0;
        },
        write: (offset) => {
          if (host.current) host.current.scrollTop += offset;
        },
      });
    }
  }, [highlight, readOnly]);

  useEffect(() => {
    const editor = view.current;
    if (!editor) return;
    const go = (step: number) => callbacks.current.onBadge?.(step);
    const set = Decoration.set(
      (badges ?? []).map((b) =>
        Decoration.widget({
          widget: new OrderBadge(b, current !== undefined && b.steps.includes(current), go),
          side: -1,
        }).range(b.at),
      ),
    );
    editor.dispatch({ effects: setBadges.of(set) });
  }, [badges, current]);

  return (
    <div
      className="sql-editor"
      ref={host}
      style={colorVar ? ({ "--step-color": `var(${colorVar})` } as CSSProperties) : undefined}
    />
  );
}
