import { useState } from "react";
import type { ContentLang } from "../../content/lang";
import { FilterSelect } from "../FilterSelect";
import { LibraryTable, ProblemRow, type Status } from "../interviews/LibraryIndex";
import "../interviews/interviews.css";
import { type SysItem, pick } from "./content";
import { UI } from "./strings";

const LEVELS = ["Junior", "Middle", "Senior"] as const;

const words = (lang: ContentLang) =>
  lang === "vi"
    ? {
        search: "Tìm câu hỏi hoặc pattern…",
        level: "Cấp độ",
        scope: "Pattern",
        kind: "Dạng",
        question: "Câu hỏi",
        unit: () => "câu",
      }
    : {
        search: "Search questions or patterns…",
        level: "Level",
        scope: "Pattern",
        kind: "Format",
        question: "Question",
        unit: (n: number) => (n === 1 ? "question" : "questions"),
      };

/** A question catalog in the same table as the Interviews library (owner, 2026-12-03):
 *  search, status, pattern and level filters, a row per question with its pattern and level,
 *  and a pager. A row opens the question in the workspace at its own address. */
export function QuestionList({
  questions,
  solved,
  lang,
  hrefOf,
  scopes,
  initialScope,
}: {
  questions: SysItem[];
  solved: string[];
  lang: ContentLang;
  hrefOf: (id: string) => string;
  /** A group's patterns (and "mixed"), to narrow the list; each question names its scope. */
  scopes?: { id: string; label: string; has: (item: SysItem) => boolean }[];
  initialScope?: string;
}) {
  const w = words(lang);
  const t = UI[lang];
  const [query, setQuery] = useState("");
  const [status, setStatus] = useState<Status | null>(null);
  const [scope, setScope] = useState<string | null>(
    initialScope && initialScope !== "all" ? initialScope : null,
  );
  const [level, setLevel] = useState<string | null>(null);
  const [offset, setOffset] = useState(0);
  const filter =
    <T,>(set: (v: T) => void) =>
    (v: T) => {
      set(v);
      setOffset(0);
    };

  const topicOf = (q: SysItem) =>
    scopes?.find((s) => s.has(q))?.label ?? (q.kind === "case" ? t.case : t[q.kind]);
  const statusOf = (q: SysItem): Status => (solved.includes(q.id) ? "solved" : "todo");
  const needle = query.trim().toLowerCase();
  const matching = questions.filter(
    (q) =>
      (!scope || scopes?.find((s) => s.id === scope)?.has(q)) &&
      (!level || q.level === level) &&
      (!needle || `${pick(q.title, lang)} ${topicOf(q)}`.toLowerCase().includes(needle)),
  );
  const counts: Record<Status, number> = { solved: 0, started: 0, todo: 0 };
  for (const q of matching) counts[statusOf(q)] += 1;
  const shown = matching.filter((q) => !status || statusOf(q) === status);

  return (
    <section className="iv-library iv-index sx-qlist" lang={lang}>
      <LibraryTable
        lang={lang}
        tracksDrafts={false}
        counts={counts}
        status={status}
        onStatusChange={filter(setStatus)}
        items={shown}
        pageOffset={offset}
        onPageOffsetChange={setOffset}
        labels={{
          problem: w.question,
          topics: scopes ? w.scope : w.kind,
          difficulty: w.level,
          unit: w.unit,
        }}
        renderRow={(q) => (
          <ProblemRow
            key={q.id}
            href={hrefOf(q.id)}
            title={pick(q.title, lang)}
            topic={topicOf(q)}
            difficulty={q.level}
            status={statusOf(q)}
            lang={lang}
          />
        )}
        toolbar={
          <>
            <label className="iv-search">
              <svg viewBox="0 0 20 20" width="16" height="16" fill="none" aria-hidden="true">
                <circle cx="8.5" cy="8.5" r="5.5" stroke="currentColor" strokeWidth="1.5" />
                <path d="m13 13 4 4" stroke="currentColor" strokeWidth="1.5" />
              </svg>
              <span className="visually-hidden">{w.search}</span>
              <input
                type="search"
                value={query}
                placeholder={w.search}
                onChange={(e) => filter(setQuery)(e.target.value)}
              />
            </label>
            {scopes && (
              <FilterSelect
                fitViewport
                locale={lang}
                label={w.scope}
                allLabel={w.scope}
                countWord={w.scope}
                options={scopes.map((s) => ({ id: s.id, label: s.label }))}
                value={scope}
                onChange={filter(setScope)}
              />
            )}
            <FilterSelect
              fitViewport
              locale={lang}
              label={w.level}
              allLabel={w.level}
              countWord={w.level}
              options={LEVELS.map((id) => ({ id, label: id }))}
              value={level}
              onChange={filter(setLevel)}
            />
          </>
        }
      />
    </section>
  );
}
