import type { ReactNode } from "react";
import { ChalkPlot } from "./Brand";
import "./practice.css";

/** The line behind a Practice hero, in cells of its 68px ruling from the lower left. */
const HERO_LINE = [
  [-1, 1],
  [5, 1],
  [9, 0],
  [14, 2],
  [19, 1],
  [25, 3],
  [40, 3],
] as const;

const two = (n: number) => String(n).padStart(2, "0");

/** The green board a Practice page opens with: its title and accent line, what it trains,
 *  and its three steps, over the ruled ground and the chalk line. Shared by Data Modeling
 *  and the SQL interview library (2026-11-13), so both open the same way. */
export function PracticeHero({
  title,
  accent,
  lead,
  process,
  children,
}: {
  title: string;
  accent: string;
  lead: string;
  process: readonly string[];
  /** Under the lead, e.g. the library's counts. */
  children?: ReactNode;
}) {
  return (
    <section className="practice-hero" aria-labelledby="practice-title">
      <ChalkPlot points={HERO_LINE} cell={68} lit={3} />
      <div>
        <h1 id="practice-title">
          {title}
          <span>{accent}</span>
        </h1>
        <p className="lead">{lead}</p>
        {children}
      </div>
      <ol className="practice-process">
        {process.map((line, i) => (
          <li key={line}>
            <span>{two(i + 1)}</span>
            {line}
          </li>
        ))}
      </ol>
    </section>
  );
}
