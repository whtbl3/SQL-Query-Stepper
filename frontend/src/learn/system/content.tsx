import { type ReactNode, useEffect, useState } from "react";
import type { ContentLang } from "../../content/lang";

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

function inline(text: string): ReactNode[] {
  const out: ReactNode[] = [];
  const pattern = /\*\*([^*]+)\*\*|`([^`]+)`/g;
  let last = 0;
  for (let m = pattern.exec(text); m; m = pattern.exec(text)) {
    if (m.index > last) out.push(text.slice(last, m.index));
    out.push(
      m[1] !== undefined ? (
        <strong key={m.index}>{m[1]}</strong>
      ) : (
        <code key={m.index}>{m[2]}</code>
      ),
    );
    last = m.index + m[0].length;
  }
  if (last < text.length) out.push(text.slice(last));
  return out;
}

const cells = (row: string) =>
  row
    .trim()
    .replace(/^\||\|$/g, "")
    .split("|")
    .map((c) => c.trim());

export function Rich({ text, className }: { text: string; className?: string }) {
  const blocks = text.trim().split(/\n\s*\n/);
  return (
    <div className={className}>
      {blocks.map((block, i) => {
        const lines = block.split("\n").map((l) => l.trim());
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
