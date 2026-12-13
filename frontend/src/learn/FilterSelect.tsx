import { useEffect, useId, useLayoutEffect, useMemo, useRef, useState } from "react";

export interface FilterOption {
  id: string;
  label: string;
  /** A class the label wears, e.g. a level's coloured tag ("exercise-tag level-easy"). */
  tag?: string;
}

/** Past this many options the panel gets a box to narrow the list. */
const SEARCH_FROM = 8;

type Props = {
  label: string;
  options: FilterOption[];
  /** What the trigger says when nothing is chosen, e.g. "Tất cả chủ đề". */
  allLabel: string;
  /** "Tên một mục" for a single choice, or a count word for several: `${n} ${countWord}`. */
  countWord: string;
  hint?: string;
  locale?: "vi" | "en";
  fitViewport?: boolean;
} & (
  | { multiple: true; value: string[]; onChange: (next: string[]) => void }
  | { multiple?: false; value: string | null; onChange: (next: string | null) => void }
);

/** A dropdown filter: one choice or several, a reset, and a box to narrow a long list. It
 *  closes on a click outside and on Escape, which hands the focus back to the trigger. */
export function FilterSelect(props: Props) {
  const { label, options, allLabel, countWord, hint, fitViewport } = props;
  const vi = props.locale === "vi";
  const [open, setOpen] = useState(false);
  const [needle, setNeedle] = useState("");
  const root = useRef<HTMLDivElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);
  const panelRef = useRef<HTMLDivElement>(null);
  const panelId = useId();
  const chosen: string[] = props.multiple ? props.value : props.value ? [props.value] : [];

  useEffect(() => {
    if (!open) return;
    const outside = (event: PointerEvent) => {
      if (!root.current?.contains(event.target as Node)) setOpen(false);
    };
    const onKey = (event: KeyboardEvent) => {
      if (event.key !== "Escape") return;
      setOpen(false);
      trigger.current?.focus();
    };
    document.addEventListener("pointerdown", outside);
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("pointerdown", outside);
      document.removeEventListener("keydown", onKey);
    };
  }, [open]);

  useLayoutEffect(() => {
    const panel = panelRef.current;
    const button = trigger.current;
    if (!open || !fitViewport || !panel || !button) return;
    const viewport = window.visualViewport;
    const fit = () => {
      const visibleTop = viewport?.offsetTop ?? 0;
      const visibleBottom = visibleTop + (viewport?.height ?? window.innerHeight);
      const anchor = button.getBoundingClientRect();
      // Keep the 6px gap from the trigger and an 8px margin at the screen edge.
      const below = visibleBottom - anchor.bottom - 14;
      const above = anchor.top - visibleTop - 14;
      panel.style.removeProperty("--filter-panel-max-height");
      const opensAbove = panel.getBoundingClientRect().height > below && above > below;
      panel.toggleAttribute("data-opens-above", opensAbove);
      panel.style.setProperty(
        "--filter-panel-max-height",
        `${Math.max(0, opensAbove ? above : below)}px`,
      );
    };
    fit();
    window.addEventListener("resize", fit);
    viewport?.addEventListener("resize", fit);
    return () => {
      window.removeEventListener("resize", fit);
      viewport?.removeEventListener("resize", fit);
    };
  }, [open, fitViewport]);

  const shown = useMemo(() => {
    const q = needle.trim().toLowerCase();
    return q ? options.filter((o) => o.label.toLowerCase().includes(q)) : options;
  }, [options, needle]);

  function toggle(id: string) {
    if (props.multiple) {
      props.onChange(chosen.includes(id) ? chosen.filter((c) => c !== id) : [...chosen, id]);
    } else {
      props.onChange(props.value === id ? null : id);
      setOpen(false);
      trigger.current?.focus();
    }
  }
  function reset() {
    if (props.multiple) props.onChange([]);
    else props.onChange(null);
  }

  const summary =
    chosen.length === 0
      ? allLabel
      : chosen.length === 1
        ? (options.find((o) => o.id === chosen[0])?.label ?? chosen[0])
        : `${chosen.length} ${countWord}`;

  return (
    <div className="filter-select" ref={root} data-active={chosen.length > 0 || undefined}>
      <span className="filter-label">{label}</span>
      <button
        type="button"
        ref={trigger}
        className="filter-trigger"
        aria-haspopup="listbox"
        aria-expanded={open}
        aria-controls={panelId}
        onClick={() => setOpen(!open)}
      >
        <span>{summary}</span>
        <svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true">
          <path
            d="M2.5 4.5 6 8l3.5-3.5"
            fill="none"
            stroke="currentColor"
            strokeWidth="1.6"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
      </button>
      {open && (
        <div
          className="filter-panel"
          id={panelId}
          ref={panelRef}
          data-fit-viewport={fitViewport || undefined}
        >
          <button
            type="button"
            className="filter-panel-head"
            aria-label={`${vi ? "Đóng" : "Close"} ${label.toLowerCase()}`}
            onClick={() => {
              setOpen(false);
              trigger.current?.focus();
            }}
          >
            <strong>{label}</strong>
            <svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true">
              <path
                d="M2.5 7.5 6 4l3.5 3.5"
                fill="none"
                stroke="currentColor"
                strokeWidth="1.6"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>
          </button>
          {options.length >= SEARCH_FROM && (
            <input
              type="search"
              className="filter-find"
              value={needle}
              placeholder={vi ? "Tìm trong danh sách…" : "Filter list…"}
              aria-label={`${vi ? "Lọc" : "Filter"} ${label.toLowerCase()}`}
              onChange={(e) => setNeedle(e.target.value)}
            />
          )}
          <ul className="filter-options" aria-label={label}>
            {shown.map((o) => {
              const on = chosen.includes(o.id);
              return (
                <li key={o.id}>
                  <label className={on ? "on" : undefined}>
                    <input
                      type={props.multiple ? "checkbox" : "radio"}
                      name={props.multiple ? undefined : panelId}
                      checked={on}
                      onChange={() => toggle(o.id)}
                    />
                    <span className="filter-box" aria-hidden="true" />
                    <span className={o.tag}>{o.label}</span>
                  </label>
                </li>
              );
            })}
            {shown.length === 0 && (
              <li className="filter-none">{vi ? "Không có kết quả" : "No matches"}</li>
            )}
          </ul>
          <div className="filter-foot">
            {hint && <span className="filter-hint">{hint}</span>}
            <button
              type="button"
              className="filter-reset"
              onClick={reset}
              disabled={!chosen.length}
            >
              {vi ? "Đặt lại" : "Reset"}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
