import { useRef } from "react";
import { ClauseIcon } from "./icons";
import samples from "./samples.json";

export type SampleExample = (typeof samples.examples)[number];

/** The example queries on the sample shop (spec 018), as cards. */
export function ExampleList({
  onPick,
  compact,
  starter,
  current,
}: {
  onPick: (sql: string) => void;
  compact?: boolean;
  starter?: SampleExample;
  /** The query now in use: the example with this text is marked. */
  current?: string;
}) {
  return (
    <ul className={compact ? "examples compact" : "examples"} aria-label="Example queries">
      {(starter ? [starter, ...samples.examples] : samples.examples).map((e) => (
        <li key={e.title}>
          <button
            type="button"
            className={e.sql === current ? "example selected" : "example"}
            aria-current={e.sql === current ? "true" : undefined}
            onClick={() => onPick(e.sql)}
          >
            <span className="example-icon">
              <ClauseIcon kind={e.icon} label={e.iconLabel ?? ""} size={18} />
            </span>
            <span className="example-title">{e.title}</span>
            <span className="example-text">{e.description}</span>
          </button>
        </li>
      ))}
    </ul>
  );
}

/** The same examples from the editor bar, at any time: a menu that closes once one is
 *  chosen (or on Escape, which `details` handles by focus; a click outside closes it too). */
export function ExamplesMenu({
  onPick,
  starter,
  label = "Examples",
  current,
}: {
  onPick: (sql: string) => void;
  starter?: SampleExample;
  label?: string;
  /** The query now in use; when it is an example, the trigger names it. */
  current?: string;
}) {
  const chosen = [...(starter ? [starter] : []), ...samples.examples].find(
    (e) => e.sql === current,
  );
  const menu = useRef<HTMLDetailsElement>(null);
  const close = () => menu.current?.removeAttribute("open");
  const closeAndFocus = () => {
    close();
    menu.current?.querySelector("summary")?.focus({ preventScroll: true });
  };
  return (
    <details
      ref={menu}
      className="examples-menu"
      // Opens below the editor's bar, over the meaning, when there is room for a few
      // examples there; else above it, over the SQL. Either way it fits in the window and
      // its list scrolls.
      onToggle={(e) => {
        const menu = e.currentTarget;
        const bar = (menu.closest(".editor-bar") ?? menu).getBoundingClientRect();
        // Above, the list must stay inside the pane that holds the editor (it clips).
        const pane = menu.closest(".editor-pane")?.getBoundingClientRect();
        const below = window.innerHeight - bar.bottom - 18;
        const above = bar.top - Math.max(pane?.top ?? 0, 0) - 12;
        const down = below >= 260 || below >= above;
        menu.classList.toggle("below", down);
        menu.style.setProperty("--room", `${Math.max(down ? below : above, 120)}px`);
      }}
      onKeyDown={(e) => e.key === "Escape" && closeAndFocus()}
      onBlur={(e) => {
        if (!e.currentTarget.contains(e.relatedTarget as Node | null)) close();
      }}
    >
      <summary title={chosen ? `${label}: ${chosen.title}` : undefined}>
        {chosen ? chosen.title : label}
      </summary>
      <div className="examples-popover">
        <ExampleList
          compact
          current={current}
          starter={starter}
          onPick={(sql) => {
            closeAndFocus();
            onPick(sql);
          }}
        />
      </div>
    </details>
  );
}
