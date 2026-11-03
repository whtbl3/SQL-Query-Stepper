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
      // Opens below the button, over the meaning, always in the same place; the list
      // scrolls within the room down to the bottom of the window.
      onToggle={(e) => {
        const menu = e.currentTarget;
        menu.classList.add("below");
        // Measured from where the list itself starts (it is placed by the editor's box).
        const top = menu.querySelector(".examples-popover")?.getBoundingClientRect().top;
        if (top !== undefined) {
          menu.style.setProperty("--room", `${Math.max(window.innerHeight - top - 12, 220)}px`);
        }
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
