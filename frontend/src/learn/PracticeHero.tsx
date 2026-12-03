import type { ReactNode } from "react";
import { PageTitleRow } from "./PageActions";
import "./practice.css";

const two = (n: number) => String(n).padStart(2, "0");

/** The head a Practice page opens with: its title and second line, what it trains, and its
 *  three steps in a row; the library starts under it on the first screen (Hallmark redesign,
 *  2026-12-02). Shared by Data Modeling and the interview libraries, so all open the same way. */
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
      <PageTitleRow>
        <h1 id="practice-title">
          {title}
          <span>{accent}</span>
        </h1>
      </PageTitleRow>
      <div>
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
