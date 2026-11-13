import { useId, useState } from "react";
import { type Chip, type Diagram, MAX_CHIPS, type Region } from "./diagrams";
import { t } from "./lang";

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
      title={
        on
          ? t("Hiện mọi dòng", "Show all rows")
          : t(
              `Chỉ hiện các dòng này (${region.chips.length})`,
              `Show only these rows (${region.chips.length})`,
            )
      }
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
  const [hover, setHover] = useState<string | null>(null);
  const regions = diagram.regions;
  const [left, both, right] = regions;
  // Two true circles; the kept parts filled. Each part is also a target to pick it.
  const shape = (region: Region, props: React.SVGProps<SVGCircleElement>) => (
    <circle
      {...props}
      className={[
        "venn-area",
        region.kept ? "kept" : "dropped",
        selected === region.id ? "selected" : "",
        hover === region.id ? "hover" : "",
      ]
        .filter(Boolean)
        .join(" ")}
      onClick={() => onSelect(selected === region.id ? null : region)}
      onPointerEnter={() => setHover(region.id)}
      onPointerLeave={() => setHover(null)}
    />
  );
  return (
    <div className="venn">
      <svg className="venn-shapes" viewBox="0 0 300 150" aria-hidden="true">
        <defs>
          <clipPath id={`${id}-r`}>
            <circle cx="185" cy="80" r="62" />
          </clipPath>
          <mask id={`${id}-not-r`}>
            <rect width="300" height="150" fill="white" />
            <circle cx="185" cy="80" r="62" fill="black" />
          </mask>
          <mask id={`${id}-not-l`}>
            <rect width="300" height="150" fill="white" />
            <circle cx="115" cy="80" r="62" fill="black" />
          </mask>
        </defs>
        {/* A condition Venn (spec 049): the frame is every row; outside both circles,
            the rows no vế keeps. */}
        {diagram.outside && (
          <rect className="venn-universe" x="4" y="4" width="292" height="142" rx="10" />
        )}
        {shape(left, { cx: 115, cy: 80, r: 62, mask: `url(#${id}-not-r)` })}
        {shape(right, { cx: 185, cy: 80, r: 62, mask: `url(#${id}-not-l)` })}
        {shape(both, { cx: 115, cy: 80, r: 62, clipPath: `url(#${id}-r)` })}
        <circle className="venn-ring" cx="115" cy="80" r="62" />
        <circle className="venn-ring" cx="185" cy="80" r="62" />
        <text className="venn-name" x="50" y="34" textAnchor="end">
          {diagram.left}
        </text>
        <text className="venn-name" x="250" y="34" textAnchor="start">
          {diagram.right}
        </text>
        {[
          [left, 88],
          [both, 150],
          [right, 212],
        ].map(([region, x]) => (
          <text
            key={(region as Region).id}
            className={`venn-count${(region as Region).kept ? " kept" : ""}`}
            x={x as number}
            y="89"
            textAnchor="middle"
          >
            {(region as Region).chips.length}
          </text>
        ))}
        {diagram.outside && (
          <text className="venn-count outside" x="22" y="136" textAnchor="middle">
            {diagram.outside.chips.length}
          </text>
        )}
      </svg>
      <div className={diagram.outside ? "venn-columns with-outside" : "venn-columns"}>
        {[...regions, ...(diagram.outside ? [diagram.outside] : [])].map((region) => (
          <Part
            key={region.id}
            region={region}
            selected={selected}
            onSelect={onSelect}
            className={`venn-part ${region.id}${hover === region.id ? " hover" : ""}`}
            max={24}
          />
        ))}
      </div>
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
