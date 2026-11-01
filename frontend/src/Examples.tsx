import { useRef } from "react";
import { ClauseIcon } from "./icons";
import samples from "./samples.json";

/** The example queries on the sample shop (spec 018), as cards. */
export function ExampleList({
  onPick,
  compact,
}: { onPick: (sql: string) => void; compact?: boolean }) {
  return (
    <ul className={compact ? "examples compact" : "examples"} aria-label="Example queries">
      {samples.examples.map((e) => (
        <li key={e.title}>
          <button type="button" className="example" onClick={() => onPick(e.sql)}>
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
export function ExamplesMenu({ onPick }: { onPick: (sql: string) => void }) {
  const menu = useRef<HTMLDetailsElement>(null);
  const close = () => menu.current?.removeAttribute("open");
  return (
    <details
      ref={menu}
      className="examples-menu"
      // Open towards the side with more room, so no example is cut off at the pane's top
      // or bottom; the list scrolls within that room.
      onToggle={(e) => {
        const box = e.currentTarget.getBoundingClientRect();
        const above = box.top;
        const below = window.innerHeight - box.bottom;
        e.currentTarget.classList.toggle("below", below > above);
        e.currentTarget.style.setProperty("--room", `${Math.max(above, below) - 16}px`);
      }}
      onKeyDown={(e) => e.key === "Escape" && close()}
      onBlur={(e) => {
        if (!e.currentTarget.contains(e.relatedTarget as Node | null)) close();
      }}
    >
      <summary>Examples</summary>
      <div className="examples-popover">
        <ExampleList
          compact
          onPick={(sql) => {
            close();
            onPick(sql);
          }}
        />
      </div>
    </details>
  );
}
