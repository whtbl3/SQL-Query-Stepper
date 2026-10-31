import { useId, useState } from "react";
import { type Chip, type Diagram, MAX_CHIPS, type Region } from "./diagrams";

interface Props {
  diagram: Diagram;
  /** The part whose rows the table shows, if any. */
  selected: string | null;
  onSelect: (region: Region | null) => void;
  /** Window lanes: each row's frame (row indexes), to draw for the pointed row. */
  frames?: (number[] | null)[] | null;
}

function Chips({ chips, max, frame }: { chips: Chip[]; max: number; frame?: Set<number> }) {
  const shown = chips.slice(0, max);
  return (
    <span className="chips">
      {shown.map((c, i) => (
        <span
          // Chips have no id of their own; their place in the part is stable.
          // biome-ignore lint/suspicious/noArrayIndexKey: see above
          key={i}
          className={[
            "chip",
            c.tone ? `chip-${c.tone}` : "",
            c.row !== null && frame?.has(c.row) ? "in-frame" : "",
          ]
            .filter(Boolean)
            .join(" ")}
          title={c.title}
          data-row={c.row ?? undefined}
        >
          {c.label}
        </span>
      ))}
      {chips.length > shown.length && (
        <span className="chip chip-more">+{chips.length - shown.length}</span>
      )}
    </span>
  );
}

/** One clickable part of a diagram: picking it filters the table to its rows. */
function Part({
  region,
  selected,
  onSelect,
  className,
  max,
  children,
}: {
  region: Region;
  selected: string | null;
  onSelect: Props["onSelect"];
  className: string;
  max: number;
  children?: React.ReactNode;
}) {
  const on = selected === region.id;
  return (
    <button
      type="button"
      className={`${className}${region.kept ? " kept" : " dropped"}${on ? " selected" : ""}`}
      aria-pressed={on}
      title={on ? "Show all rows" : `Show only these rows (${region.chips.length})`}
      onClick={() => onSelect(on ? null : region)}
    >
      <span className="part-head">
        <span className="part-label">{region.label}</span>
        <span className="part-count">{region.chips.length}</span>
      </span>
      {region.note && <span className="part-note">{region.note}</span>}
      {children ?? <Chips chips={region.chips} max={max} />}
    </button>
  );
}

function Venn({
  diagram,
  selected,
  onSelect,
}: Props & { diagram: Extract<Diagram, { kind: "venn" }> }) {
  const id = useId();
  const [left, both, right] = diagram.regions;
  return (
    <div className="venn">
      <svg
        className="venn-shapes"
        viewBox="0 0 600 170"
        preserveAspectRatio="none"
        aria-hidden="true"
      >
        <defs>
          <clipPath id={`${id}-r`}>
            <ellipse cx="380" cy="85" rx="180" ry="80" />
          </clipPath>
          <mask id={`${id}-not-r`}>
            <rect width="600" height="170" fill="white" />
            <ellipse cx="380" cy="85" rx="180" ry="80" fill="black" />
          </mask>
          <mask id={`${id}-not-l`}>
            <rect width="600" height="170" fill="white" />
            <ellipse cx="220" cy="85" rx="180" ry="80" fill="black" />
          </mask>
        </defs>
        {left.kept && (
          <ellipse className="fill" cx="220" cy="85" rx="180" ry="80" mask={`url(#${id}-not-r)`} />
        )}
        {both.kept && (
          <ellipse className="fill" cx="220" cy="85" rx="180" ry="80" clipPath={`url(#${id}-r)`} />
        )}
        {right.kept && (
          <ellipse className="fill" cx="380" cy="85" rx="180" ry="80" mask={`url(#${id}-not-l)`} />
        )}
        <ellipse className="ring" cx="220" cy="85" rx="180" ry="80" />
        <ellipse className="ring" cx="380" cy="85" rx="180" ry="80" />
      </svg>
      <span className="venn-name left">{diagram.left}</span>
      <span className="venn-name right">{diagram.right}</span>
      <Part
        region={left}
        selected={selected}
        onSelect={onSelect}
        className="venn-part left"
        max={10}
      />
      <Part
        region={both}
        selected={selected}
        onSelect={onSelect}
        className="venn-part both"
        max={14}
      />
      <Part
        region={right}
        selected={selected}
        onSelect={onSelect}
        className="venn-part right"
        max={10}
      />
    </div>
  );
}

function Lanes({
  diagram,
  selected,
  onSelect,
  frames,
}: Props & { diagram: Extract<Diagram, { kind: "lanes" }> }) {
  const [pointed, setPointed] = useState<number | null>(null);
  const frame = new Set(pointed !== null ? (frames?.[pointed] ?? []) : []);
  return (
    <div
      className="lanes"
      onPointerOver={(e) => {
        const row = (e.target as HTMLElement).dataset.row;
        setPointed(row !== undefined ? Number(row) : null);
      }}
      onPointerLeave={() => setPointed(null)}
    >
      {diagram.regions.map((lane) => (
        <Part
          key={lane.id}
          region={lane}
          selected={selected}
          onSelect={onSelect}
          className="lane"
          max={MAX_CHIPS}
        >
          <Chips chips={lane.chips} max={MAX_CHIPS} frame={frame} />
        </Part>
      ))}
    </div>
  );
}

/** A step's diagram (spec 024): its parts hold the rows as chips; clicking a part filters
 *  the table below to its rows. */
export function StepDiagram(props: Props) {
  const { diagram, selected, onSelect } = props;
  return (
    <figure className={`diagram diagram-${diagram.kind}`}>
      {diagram.kind === "venn" ? (
        <Venn {...props} diagram={diagram} />
      ) : diagram.kind === "lanes" ? (
        <Lanes {...props} diagram={diagram} />
      ) : (
        <div className={diagram.kind === "sieve" ? "sieve" : "baskets"}>
          {diagram.regions.map((r) => (
            <Part
              key={r.id}
              region={r}
              selected={selected}
              onSelect={onSelect}
              className={diagram.kind === "sieve" ? `sieve-part sieve-${r.id}` : "basket"}
              max={diagram.kind === "sieve" ? MAX_CHIPS : 24}
            />
          ))}
        </div>
      )}
      <figcaption>{diagram.caption}</figcaption>
    </figure>
  );
}
