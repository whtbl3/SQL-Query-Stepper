import type { ReactNode } from "react";
import type { ContentLang } from "../../content/lang";
import { pythonSpans } from "../PythonCode";
import { sqlSpans } from "../SqlCode";

/** Reading components for System Design articles (2026-12-03): each one carries a kind of
 *  knowledge prose alone carries badly (a flow, a sequence in time, a state before and after,
 *  a comparison). They sit inside the explanation they serve, never as decoration. */

/** A numbered figure with its caption under it. */
export function Figure({
  n,
  caption,
  children,
  lang,
}: {
  n: number;
  caption: ReactNode;
  children: ReactNode;
  lang: ContentLang;
}) {
  return (
    <figure className="fx-figure">
      <div className="fx-figure-body">{children}</div>
      <figcaption>
        <span>
          {lang === "vi" ? "Hình" : "Figure"} {n}.
        </span>{" "}
        {caption}
      </figcaption>
    </figure>
  );
}

/** Boxes joined by arrows, left to right (top to bottom on a narrow screen). A step may name
 *  what it holds in `code` and what goes wrong there in `tone`. */
export function Flow({
  steps,
  label,
}: {
  steps: { title: string; detail?: ReactNode; tone?: "risk" | "ok" | "side" }[];
  label: string;
}) {
  return (
    <ol className="fx-flow" aria-label={label}>
      {steps.map((s) => (
        <li key={s.title} className={s.tone ? `is-${s.tone}` : undefined}>
          <strong>{s.title}</strong>
          {s.detail && <small>{s.detail}</small>}
        </li>
      ))}
    </ol>
  );
}

/** What happened when: the time, the event, and what it left behind. */
export function Timeline({
  events,
  label,
}: {
  events: { at: string; what: ReactNode; tone?: "risk" | "ok" }[];
  label: string;
}) {
  return (
    <ol className="fx-timeline" aria-label={label}>
      {events.map((e) => (
        <li key={e.at} className={e.tone ? `is-${e.tone}` : undefined}>
          <time>{e.at}</time>
          <div>{e.what}</div>
        </li>
      ))}
    </ol>
  );
}

/** A table's rows before and after an event, side by side; changed rows marked. */
export function StateChange({
  columns,
  before,
  after,
  labels,
  footer,
}: {
  columns: string[];
  before: { cells: string[]; mark?: boolean }[];
  after: { cells: string[]; mark?: boolean }[];
  labels: [string, string];
  footer?: [ReactNode, ReactNode];
}) {
  const table = (rows: typeof before, label: string, foot?: ReactNode) => (
    <div className="fx-state">
      <p className="fx-state-label">{label}</p>
      <table>
        <thead>
          <tr>
            {columns.map((c) => (
              <th key={c}>
                <code>{c}</code>
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            // biome-ignore lint/suspicious/noArrayIndexKey: fixed rows, never reordered
            <tr key={i} className={r.mark ? "is-mark" : undefined}>
              {r.cells.map((c, j) => (
                // biome-ignore lint/suspicious/noArrayIndexKey: fixed cells
                <td key={j}>{c}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      {foot && <p className="fx-state-foot">{foot}</p>}
    </div>
  );
  return (
    <div className="fx-states">
      {table(before, labels[0], footer?.[0])}
      <span className="fx-states-arrow" aria-hidden="true">
        →
      </span>
      {table(after, labels[1], footer?.[1])}
    </div>
  );
}

/** A code example with its language and, optionally, a line of what it shows. */
/** A code sample as the editor shows it (owner, 2026-12-03): its colours, its ground and line
 *  numbers. `lang` labels the block; one starting "python" or "sql" is coloured by its grammar. */
export function Code({ lang, children }: { lang: string; children: string }) {
  const code = children.trim();
  const spans = /^python/i.test(lang)
    ? pythonSpans(code)
    : /^sql/i.test(lang)
      ? sqlSpans(code)
      : code.split(/(\n)/);
  const lines: ReactNode[][] = [[]];
  for (const s of spans) {
    if (s === "\n") lines.push([]);
    else lines[lines.length - 1].push(s);
  }
  return (
    <div className="fx-code sql-code">
      <span className="fx-code-lang">{lang}</span>
      <pre>
        <code>
          {lines.map((line, i) => (
            // biome-ignore lint/suspicious/noArrayIndexKey: lines of fixed text
            <span key={i} className="fx-code-line">
              <span className="fx-code-n" aria-hidden="true">
                {i + 1}
              </span>
              <span>{line.length ? line : " "}</span>
            </span>
          ))}
        </code>
      </pre>
    </div>
  );
}

/** A side note: a limit, an exception, a trap. */
export function Note({
  title,
  icon,
  children,
}: { title: string; icon?: string; children: ReactNode }) {
  return (
    <aside className="fx-note">
      <strong>
        {icon && (
          <span className="fx-note-icon" aria-hidden="true">
            {icon}
          </span>
        )}
        {title}
      </strong>
      <div>{children}</div>
    </aside>
  );
}

/** A comparison: rows of an aspect against two or more columns. */
export function Compare({
  head,
  rows,
  caption,
}: {
  head: string[];
  rows: ReactNode[][];
  caption?: string;
}) {
  return (
    <div className="fx-compare">
      <table>
        {caption && <caption>{caption}</caption>}
        <thead>
          <tr>
            {head.map((h) => (
              <th key={h} scope="col">
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            // biome-ignore lint/suspicious/noArrayIndexKey: fixed rows
            <tr key={i}>
              {r.map((c, j) =>
                j === 0 ? (
                  // biome-ignore lint/suspicious/noArrayIndexKey: fixed cells
                  <th key={j} scope="row">
                    {c}
                  </th>
                ) : (
                  // biome-ignore lint/suspicious/noArrayIndexKey: fixed cells
                  <td key={j}>{c}</td>
                ),
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

/** The works an article rests on; a link only where one was checked. */
export function References({
  id,
  title,
  items,
}: {
  id: string;
  title: ReactNode;
  items: { text: ReactNode; url?: string; note?: ReactNode }[];
}) {
  return (
    <section className="fx-refs">
      <h2 id={id}>{title}</h2>
      <ol>
        {items.map((r, i) => (
          // biome-ignore lint/suspicious/noArrayIndexKey: fixed list
          <li key={i}>
            {r.url ? (
              <a href={r.url} target="_blank" rel="noreferrer">
                {r.text}{" "}
                <span className="sx-glyph" aria-hidden="true">
                  ↗
                </span>
              </a>
            ) : (
              r.text
            )}
            {r.note && <small>{r.note}</small>}
          </li>
        ))}
      </ol>
    </section>
  );
}
