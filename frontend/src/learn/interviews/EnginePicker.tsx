import { useEffect, useId, useRef, useState } from "react";

export interface EngineInfo {
  name: string;
  label: string;
  available: boolean;
}

/** A line under each engine's name in the menu. */
const ABOUT: Record<string, string> = {
  postgres: "PostgreSQL 16 server",
  sqlite: "SQLite 3, in memory",
  duckdb: "In-process analytics engine",
  pandas: "Python, pandas DataFrames",
  pyspark: "Python, PySpark DataFrame API",
};

/** Choose the engine a query runs on (2026-11-26); every engine is graded on the same rows.
 *  A button and a listbox of its own, not the system's <select>: the native menu cannot
 *  take the app's colours. Arrow keys move, Enter or Space chooses, Escape closes. */
export function EnginePicker({
  engines,
  value,
  onChange,
}: {
  engines: EngineInfo[];
  value: string;
  onChange: (next: string) => void;
}) {
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(0);
  const root = useRef<HTMLDivElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);
  const list = useRef<HTMLDivElement>(null);
  const id = useId();
  const current = engines.find((item) => item.name === value) ?? engines[0];

  useEffect(() => {
    if (!open) return;
    const away = (event: PointerEvent) => {
      if (!root.current?.contains(event.target as Node)) setOpen(false);
    };
    document.addEventListener("pointerdown", away);
    list.current?.focus();
    return () => document.removeEventListener("pointerdown", away);
  }, [open]);

  if (!current) return null;
  const show = () => {
    setActive(Math.max(0, engines.indexOf(current)));
    setOpen(true);
  };
  const choose = (index: number) => {
    const picked = engines[index];
    if (picked) onChange(picked.name);
    setOpen(false);
    trigger.current?.focus();
  };
  const keys = (event: React.KeyboardEvent) => {
    if (event.key === "ArrowDown" || event.key === "ArrowUp") {
      event.preventDefault();
      const step = event.key === "ArrowDown" ? 1 : -1;
      setActive((at) => (at + step + engines.length) % engines.length);
    } else if (event.key === "Home" || event.key === "End") {
      event.preventDefault();
      setActive(event.key === "Home" ? 0 : engines.length - 1);
    } else if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      choose(active);
    } else if (event.key === "Escape" || event.key === "Tab") {
      setOpen(false);
      if (event.key === "Escape") trigger.current?.focus();
    }
  };

  return (
    <div className="iv-engine" ref={root} data-open={open || undefined}>
      <button
        ref={trigger}
        type="button"
        className="iv-engine-trigger"
        aria-haspopup="listbox"
        aria-expanded={open}
        aria-controls={id}
        title="The engine your query runs on"
        onClick={() => (open ? setOpen(false) : show())}
        onKeyDown={(event) => {
          if (event.key === "ArrowDown" || event.key === "ArrowUp") {
            event.preventDefault();
            show();
          }
        }}
      >
        <span className="engine-dot" aria-hidden="true" />
        <span className="visually-hidden">Engine: </span>
        {current.label}
        <svg className="iv-engine-chevron" viewBox="0 0 12 12" aria-hidden="true">
          <path d="M3 4.5 6 7.5 9 4.5" />
        </svg>
      </button>
      {open && (
        <div
          ref={list}
          id={id}
          className="iv-engine-menu"
          // biome-ignore lint/a11y/useSemanticElements: a <select> cannot take the app's colours
          role="listbox"
          tabIndex={-1}
          aria-label="Engine"
          aria-activedescendant={`${id}-${active}`}
          onKeyDown={keys}
        >
          {engines.map((item, index) => (
            // biome-ignore lint/a11y/useFocusableInteractive: focus stays on the listbox (aria-activedescendant)
            <div
              key={item.name}
              id={`${id}-${index}`}
              // biome-ignore lint/a11y/useSemanticElements: an option of the listbox above
              role="option"
              aria-selected={item.name === current.name}
              data-active={index === active || undefined}
              onPointerMove={() => setActive(index)}
              onClick={() => choose(index)}
              onKeyDown={keys}
            >
              <span className="iv-engine-name">{item.label}</span>
              <span className="iv-engine-about">{ABOUT[item.name] ?? ""}</span>
              <svg className="iv-engine-check" viewBox="0 0 16 16" aria-hidden="true">
                <path d="M3.5 8.5 6.5 11.5 12.5 4.5" />
              </svg>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
