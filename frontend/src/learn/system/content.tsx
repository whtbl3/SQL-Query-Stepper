import { type ReactNode, useEffect, useState } from "react";
import type { ContentLang } from "../../content/lang";
import { pythonSpans } from "../PythonCode";
import { sqlSpans } from "../SqlCode";
import { Code as CodeSample } from "./figures";
import { ReadingFigure } from "./readingFigures";

/** System Design's catalog and grading (spec 067). Texts are Vietnamese first; English is
 *  added later, so a text may have only `vi`. */
export type Text = { vi: string; en?: string };
export type Kind = "single" | "multi" | "ordering" | "matching" | "case";

export interface SysItem {
  id: string;
  kind: Kind;
  node: string;
  level: "Junior" | "Middle" | "Senior";
  skill: string;
  minutes: number;
  /** A short name for lists; never names the expected pattern. */
  title: Text;
  prompt: Text;
  /** Graduated hints, shown one at a time on request. */
  hints?: Text[];
  options?: Text[];
  steps?: Text[];
  /** A case's decisions (rubric hidden until submit). */
  caseSteps?: CaseStep[];
  requirements?: [Text, Text][];
  left?: Text[];
  right?: Text[];
}

export interface CaseStep {
  kind: "single" | "multi";
  prompt: Text;
  options: Text[];
}

export interface SysNode {
  id: string;
  kind: "group" | "pattern";
  /** A pattern's group. */
  group?: string;
  subgroups?: { label: Text; items: string[] }[];
  title: Text;
  summary: Text;
  reading: Text;
  sources?: { title: string; url: string; note?: string }[];
  /** A tool's roadmap: links per topic, Basic → Intermediate → Advanced. */
  topics?: {
    level: string;
    name: string;
    summary: Text;
    links: { title: string; url: string; type?: string }[];
  }[];
  items: string[];
}

export interface Catalog {
  nodes: SysNode[];
  items: SysItem[];
  solved: string[];
}

export interface Answer {
  /** What the question assesses; shown with the verdict only. */
  objective: Text;
  tags: string[];
  explain: Text;
  tradeoff: Text;
  changes_when?: Text;
  follow_up?: Text;
  spoken?: Text;
  pitfalls?: Text[];
  correct?: number[];
  solution?: number[];
  must?: [number, number][];
  why: Text[];
  /** A case: each step's rubric and answer. */
  steps?: { criterion: Text; points: number; correct: number[]; why: Text[] }[];
}

export interface Verdict {
  correct: boolean;
  score: number;
  broken?: [number, number][];
  /** A case: the points each step earned. */
  points?: number[];
  earned: { xp: number; chalk: number } | false;
  answer: Answer;
}

let request: Promise<Catalog> | null = null;

export function useCatalog(): { catalog: Catalog | null; failed: boolean } {
  const [catalog, setCatalog] = useState<Catalog | null>(null);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    request ??= fetch("/api/system", { credentials: "same-origin" }).then((r) => {
      if (!r.ok) throw new Error(String(r.status));
      return r.json();
    });
    let live = true;
    request.then(
      (c) => live && setCatalog(normalise(c)),
      () => {
        request = null;
        if (live) setFailed(true);
      },
    );
    return () => {
      live = false;
    };
  }, []);
  return { catalog, failed };
}

/** A case's `steps` are decisions, not ordering steps: keep them apart. */
function normalise(c: Catalog): Catalog {
  return {
    ...c,
    items: c.items.map((i) =>
      i.kind === "case"
        ? { ...i, caseSteps: i.steps as unknown as CaseStep[], steps: undefined }
        : i,
    ),
  };
}

export async function check(id: string, body: object): Promise<Verdict> {
  const response = await fetch(`/api/system/${id}/check`, {
    method: "POST",
    credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!response.ok) throw new Error(String(response.status));
  return response.json();
}

/** The text in the chosen language, or the Vietnamese one while English is not written. */
export const pick = (text: Text | undefined, lang: ContentLang) =>
  text ? (lang === "en" && text.en) || text.vi : "";

// ---- A small Markdown: paragraphs, - lists, | tables |, **bold** and `code` -------------

const SQL_START =
  /^(SELECT|INSERT|UPDATE|DELETE|MERGE|ALTER|WHEN|SET|CREATE|DROP|WITH|TRUNCATE)\b/i;
const PYTHON_CALL = /^[A-Za-z_][\w.]*\(.*\)|\)\.[A-Za-z_]+\(/;

/** Code coloured as in the editor (owner, 2026-12-03): SQL and Python by their grammar, names
 *  and settings in the editor's text colour. A statement too long for a line of prose stands
 *  as a block of its own, one clause a line. */
function Code({ text, lang }: { text: string; lang?: string }) {
  const kind = lang ?? (SQL_START.test(text) ? "sql" : PYTHON_CALL.test(text) ? "python" : "");
  const block = lang !== undefined || text.length >= 56;
  const shown =
    block && kind === "sql" && !text.includes("\n")
      ? text.replace(/ (WHEN|USING|SET|WHERE|SELECT|FROM|PARTITION|THEN) /g, (m, k, at) =>
          at > 0 && (k === "WHEN" || k === "WHERE" || k === "SELECT") ? `\n${k} ` : m,
        )
      : text;
  const spans = kind === "sql" ? sqlSpans(shown) : kind === "python" ? pythonSpans(shown) : shown;
  return block ? (
    <code className="sql-code sys-code is-block">{spans}</code>
  ) : (
    <code className="sql-code sys-code">{spans}</code>
  );
}

function inline(text: string): ReactNode[] {
  const out: ReactNode[] = [];
  const pattern = /\*\*([^*]+)\*\*|`([^`]+)`|\*([^*\s][^*]*)\*/g;
  let last = 0;
  for (let m = pattern.exec(text); m; m = pattern.exec(text)) {
    if (m.index > last) out.push(text.slice(last, m.index));
    out.push(
      m[1] !== undefined ? (
        <strong key={m.index}>{m[1]}</strong>
      ) : m[2] !== undefined ? (
        <Code key={m.index} text={m[2]} />
      ) : (
        <em key={m.index}>{m[3]}</em>
      ),
    );
    last = m.index + m[0].length;
  }
  // A sentence's full stop after a statement shown as a block would sit alone on its line.
  const rest = text.slice(last);
  const afterBlock = /`([^`]{56,})`$/.test(text.slice(0, last));
  if (rest && !(afterBlock && /^[.,;:]\s*$/.test(rest))) out.push(rest);
  return out;
}

const cells = (row: string) =>
  row
    .trim()
    .replace(/^\||\|$/g, "")
    .split("|")
    .map((c) => c.trim());

/** "## The problem" → "the-problem": a heading's anchor, for the page's contents. */
export const anchorOf = (label: string) =>
  `sec-${label
    .toLowerCase()
    .normalize("NFD")
    .replace(/\p{M}/gu, "")
    .replace(/đ/g, "d")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "")}`;

/** The reading's "## " sections, in order: what "On this page" lists. */
export function headingsOf(text: string): { id: string; label: string }[] {
  return text
    .split("\n")
    .map((line) => line.trim())
    .filter((line) => /^## /.test(line))
    .map((line) => {
      const label = line.slice(3).trim();
      return { id: anchorOf(label), label };
    });
}

export function Rich({ text, className }: { text: string; className?: string }) {
  // A heading is a block of its own even when no blank line follows it.
  // A fenced block (```sql … ```) is kept whole, blank lines and indentation included.
  const blocks = text
    .trim()
    .split(/(^```[a-z]*\n[\s\S]*?\n```$)/m)
    .flatMap((part) =>
      part.startsWith("```")
        ? [part]
        : part
            .replace(/^(#{2,3} .*)$/gm, "\n$1\n")
            .trim()
            .split(/\n\s*\n/)
            .filter(Boolean),
    );
  let figure = 0;
  return (
    <div className={className}>
      {blocks.map((block, i) => {
        const fence = /^```([a-z]*)\n([\s\S]*)\n```$/.exec(block);
        if (fence)
          return (
            // biome-ignore lint/suspicious/noArrayIndexKey: fixed text, never reordered
            <CodeSample key={i} lang={fence[1] || "text"}>
              {fence[2]}
            </CodeSample>
          );
        const lines = block.split("\n").map((l) => l.trim());
        // "::fig <name>": a figure from readingFigures, numbered in reading order.
        const fig = lines.length === 1 ? /^::fig ([a-z0-9-]+)$/.exec(lines[0]) : null;
        if (fig) {
          figure += 1;
          // biome-ignore lint/suspicious/noArrayIndexKey: fixed text, never reordered
          return <ReadingFigure key={i} name={fig[1]} n={figure} />;
        }
        if (lines.length === 1 && /^#{2,3} /.test(lines[0])) {
          const label = lines[0].replace(/^#+ /, "");
          return lines[0].startsWith("### ") ? (
            // biome-ignore lint/suspicious/noArrayIndexKey: fixed text, never reordered
            <h3 key={i}>{inline(label)}</h3>
          ) : (
            // biome-ignore lint/suspicious/noArrayIndexKey: fixed text, never reordered
            <h2 key={i} id={anchorOf(label)}>
              {inline(label)}
            </h2>
          );
        }
        // A list: "- " or "1. " items; a line that starts neither runs on from the item above.
        const marker = /^(- |\d+\. )/;
        if (marker.test(lines[0]) && !lines[0].startsWith("|")) {
          const ordered = /^\d+\. /.test(lines[0]);
          const items: string[] = [];
          for (const l of lines) {
            if (marker.test(l)) items.push(l.replace(marker, ""));
            else items[items.length - 1] += ` ${l}`;
          }
          const children = items.map((item, j) => (
            // biome-ignore lint/suspicious/noArrayIndexKey: fixed text, never reordered
            <li key={j}>{inline(item)}</li>
          ));
          return ordered ? (
            // biome-ignore lint/suspicious/noArrayIndexKey: fixed text, never reordered
            <ol key={i}>{children}</ol>
          ) : (
            // biome-ignore lint/suspicious/noArrayIndexKey: fixed text, never reordered
            <ul key={i}>{children}</ul>
          );
        }
        if (lines.length >= 2 && lines[0].startsWith("|") && /^\|?[\s|:-]+$/.test(lines[1])) {
          const [head, , ...rows] = lines;
          return (
            // biome-ignore lint/suspicious/noArrayIndexKey: fixed text, never reordered
            <table key={i}>
              <thead>
                <tr>
                  {cells(head).map((c, j) => (
                    // biome-ignore lint/suspicious/noArrayIndexKey: fixed text, never reordered
                    <th key={j}>{inline(c)}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {rows.map((row, r) => (
                  // biome-ignore lint/suspicious/noArrayIndexKey: fixed text, never reordered
                  <tr key={r}>
                    {cells(row).map((c, j) => (
                      // biome-ignore lint/suspicious/noArrayIndexKey: fixed text, never reordered
                      <td key={j}>{inline(c)}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          );
        }
        // A paragraph: its lines joined first, so `code` or **bold** may wrap a line.
        // biome-ignore lint/suspicious/noArrayIndexKey: fixed text, never reordered
        return <p key={i}>{inline(lines.join(" "))}</p>;
      })}
    </div>
  );
}
