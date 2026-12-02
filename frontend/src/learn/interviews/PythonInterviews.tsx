import { type ReactNode, useCallback, useEffect, useState } from "react";
import type { PythonSolution } from "../../content/adapters";
import type { PythonExercise } from "../../content/contract";
import { type ContentLang, useContentLang } from "../../content/lang";
import { PremiumGate } from "../premium/Premium";
import "../../content/practice-editor.css";
import { FilterSelect } from "../FilterSelect";
import { PASSED_KEY, PROGRESS_SYNCED, keepsProgress, progressChanged } from "../cloud";
import { hrefOf } from "../router";
import {
  LIBRARY_WORDS,
  LibraryIndex,
  STATUSES,
  STATUS_LABEL,
  SolvedSummary,
  type Status,
  StatusMark,
  TopicGroup,
  countLevels,
  countStatuses,
  useFolded,
} from "./LibraryIndex";
import {
  type FunctionExample,
  type FunctionResult,
  type FunctionSpec,
  PythonFunctionWorkspace,
} from "./PythonFunctionWorkspace";
import { TOPICS_VI } from "./topicsVi";
import "./interviews.css";

/** Interviews → Python: classic problems, LeetCode-shaped since 2026-11-27: the learner
 *  writes a function; the server runs it on the shown cases (Run) or on every case
 *  (Submit). Their IDs start with `pyi-`. */

type Level = "Easy" | "Medium" | "Hard";
export interface PythonProblem {
  id: string;
  title: string;
  topic: string;
  pattern: string;
  /** Vietnamese title and pattern line (datasets/interview_cases/titles_vi.json). */
  title_vi?: string;
  pattern_vi?: string;
  difficulty: Level;
  minutes: number;
  exercise: PythonExercise;
  function: FunctionSpec;
  examples: FunctionExample[];
  /** Premium (spec 063); without Premium a problem comes as its name only. */
  locked?: boolean;
}

/** Titles, pattern lines and topic names follow the content language (VI|EN). */
const titleOf = (p: PythonProblem, lang: ContentLang) => (lang === "vi" && p.title_vi) || p.title;
const patternOf = (p: PythonProblem, lang: ContentLang) =>
  (lang === "vi" && p.pattern_vi) || p.pattern;
const topicOf = (topic: string, lang: ContentLang) =>
  (lang === "vi" && (TOPICS_VI as Record<string, string>)[topic]) || topic;

export const isPythonProblem = (id: string) => id.startsWith("pyi-");

let request: Promise<PythonProblem[]> | null = null;
function problems(): Promise<PythonProblem[]> {
  request ??= fetch("/api/python-interviews", { credentials: "same-origin" })
    .then(async (response) => {
      if (!response.ok) throw new Error("Unable to load the Python problems.");
      const value = (await response.json()) as { problems: PythonProblem[] };
      return value.problems;
    })
    .catch((error) => {
      request = null;
      throw error;
    });
  return request;
}

async function post<T>(url: string, body: unknown): Promise<T> {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    credentials: "same-origin",
    body: JSON.stringify(body),
  });
  const value: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const error = value as { error?: { message?: string } } | null;
    throw new Error(error?.error?.message ?? "The request failed.");
  }
  return value as T;
}

function passes(): string[] {
  if (!keepsProgress()) return [];
  try {
    const value: unknown = JSON.parse(localStorage.getItem(PASSED_KEY) ?? "[]");
    return Array.isArray(value) ? value.filter((v): v is string => typeof v === "string") : [];
  } catch {
    return [];
  }
}

function usePasses() {
  const [passed, setPassed] = useState(passes);
  useEffect(() => {
    const reread = () => setPassed(passes());
    window.addEventListener(PROGRESS_SYNCED, reread);
    return () => window.removeEventListener(PROGRESS_SYNCED, reread);
  }, []);
  const pass = (id: string) =>
    setPassed((before) => {
      const next = [...new Set([...before, id])];
      if (keepsProgress()) {
        try {
          localStorage.setItem(PASSED_KEY, JSON.stringify(next));
        } catch {
          /* The workspace remains usable without storage. */
        }
        progressChanged();
      }
      return next;
    });
  return [passed, pass] as const;
}

function useProblems() {
  const [list, setList] = useState<PythonProblem[] | null>(null);
  const [error, setError] = useState("");
  const [revision, setRevision] = useState(0);
  // biome-ignore lint/correctness/useExhaustiveDependencies: revision explicitly retries a failed request.
  useEffect(() => {
    let live = true;
    setError("");
    problems().then(
      (value) => live && setList(value),
      (reason: unknown) =>
        live && setError(reason instanceof Error ? reason.message : String(reason)),
    );
    return () => {
      live = false;
    };
  }, [revision]);
  return { list, error, retry: () => setRevision((r) => r + 1) };
}

function Loading({ error, retry }: { error: string; retry: () => void }) {
  return (
    <main className="ui page iv-page">
      <div className="iv-loading">
        {error ? (
          <>
            <p role="alert">{error}</p>
            <button className="btn" type="button" onClick={retry}>
              Retry
            </button>
          </>
        ) : (
          <p aria-busy="true">Loading Python problems…</p>
        )}
      </div>
    </main>
  );
}

const fold = (text: string) =>
  text
    .normalize("NFD")
    .replace(/\p{Diacritic}/gu, "")
    .toLowerCase();

/** The list of Python problems, grouped by topic, as the SQL library is. */
export function PythonInterviewLibrary({ switcher }: { switcher: ReactNode }) {
  const { list, error, retry } = useProblems();
  const [passed] = usePasses();
  const [contentLang] = useContentLang();
  const [query, setQuery] = useState("");
  const [topic, setTopic] = useState<string | null>(null);
  const [difficulty, setDifficulty] = useState<string | null>(null);
  const [status, setStatus] = useState<Status | null>(null);
  const [isFolded, fold_] = useFolded();
  if (!list) return <Loading error={error} retry={retry} />;
  const statusOf = (p: { id: string }): Status =>
    // A Python draft is not kept, so a problem is solved or not started (2026-12-02).
    passed.includes(p.id) ? "solved" : "todo";
  const needle = fold(query.trim());
  const shown = list.filter(
    (p) =>
      (!difficulty || p.difficulty === difficulty) &&
      (!status || statusOf(p) === status) &&
      fold(
        [
          p.title,
          p.title_vi ?? "",
          p.topic,
          topicOf(p.topic, "vi"),
          p.pattern,
          p.pattern_vi ?? "",
        ].join(" "),
      ).includes(needle),
  );
  const topics = [...new Set(list.map((p) => p.topic))];
  const groups = topics
    .map((tag) => ({ tag, items: shown.filter((p) => p.topic === tag) }))
    .filter((g) => g.items.length > 0 && (!topic || g.tag === topic));
  const solved = (p: PythonProblem) => passed.includes(p.id);
  // The library speaks the content language (2026-12-02).
  const ui = contentLang;
  const words = LIBRARY_WORDS[ui];
  return (
    <LibraryIndex
      lang={ui}
      title={ui === "vi" ? "Phỏng vấn Python." : "Python interviews."}
      intro={
        ui === "vi"
          ? "Các bài phỏng vấn lập trình kinh điển bằng Python. Viết hàm, chạy thử trên ví dụ, rồi nộp cho bộ test ẩn có cả trường hợp biên và dữ liệu lớn."
          : "Classic coding-interview problems in Python. Write the function, run it on the examples, then submit it to hidden tests that include edge cases and large inputs."
      }
      label={words.library}
      tags={
        <nav className="iv-tags" aria-label="Tags">
          <button type="button" aria-pressed={!topic} onClick={() => setTopic(null)}>
            {words.all} <span>{shown.length}</span>
          </button>
          {topics.map((tag) => {
            const count = shown.filter((p) => p.topic === tag).length;
            return (
              <button
                key={tag}
                type="button"
                aria-pressed={topic === tag}
                disabled={count === 0}
                onClick={() => setTopic(topic === tag ? null : tag)}
              >
                {topicOf(tag, contentLang)} <span>{count}</span>
              </button>
            );
          })}
        </nav>
      }
      toolbar={
        <>
          <label className="iv-search">
            <svg viewBox="0 0 20 20" width="16" height="16" fill="none" aria-hidden="true">
              <circle cx="8.5" cy="8.5" r="5.5" stroke="currentColor" strokeWidth="1.5" />
              <path d="m13 13 4 4" stroke="currentColor" strokeWidth="1.5" />
            </svg>
            <span className="visually-hidden">{words.search}</span>
            <input
              type="search"
              value={query}
              placeholder={words.search}
              onChange={(event) => setQuery(event.target.value)}
            />
          </label>
          <FilterSelect
            locale={ui}
            label={words.difficulty}
            allLabel={words.allLevels}
            countWord={words.difficulty}
            options={(["Easy", "Medium", "Hard"] as const).map((id) => ({
              id,
              label: words.levels[id],
              tag: `exercise-tag level-${id.toLowerCase()}`,
            }))}
            value={difficulty}
            onChange={setDifficulty}
          />
          <FilterSelect
            locale={ui}
            label={words.status}
            allLabel={words.allStatuses}
            countWord={words.status}
            options={STATUSES.filter((id) => id !== "started").map((id) => ({
              id,
              label: STATUS_LABEL[ui][id],
            }))}
            value={status}
            onChange={(value) => setStatus(value as Status | null)}
          />
          {switcher}
        </>
      }
      summary={
        <SolvedSummary
          counts={countStatuses(list, statusOf)}
          total={list.length}
          levels={countLevels(list)}
          lang={ui}
        />
      }
    >
      {groups.map((group) => (
        <TopicGroup
          key={group.tag}
          id={`iv-py-${fold(group.tag).replace(/\W+/g, "-")}`}
          title={topicOf(group.tag, contentLang)}
          open={!isFolded(group.tag)}
          onToggle={() => fold_(group.tag)}
          meta={
            <span className="iv-group-meta">
              <span>
                {group.items.length} {words.problems}
              </span>
              <span>
                {group.items.filter(solved).length}/{group.items.length} {words.done}
              </span>
            </span>
          }
        >
          <ol className="iv-rows">
            {group.items.map((p, index) => (
              <li key={p.id} data-passed={solved(p) || undefined} data-status={statusOf(p)}>
                <StatusMark status={statusOf(p)} lang={ui} />
                <span className="iv-number">{String(index + 1).padStart(2, "0")}</span>
                <a
                  className="iv-problem-title"
                  href={hrefOf({ name: "practice", area: "interviews", item: p.id })}
                >
                  {titleOf(p, contentLang)}
                </a>
                <span className="iv-pattern">{patternOf(p, contentLang)}</span>
                <span className={`exercise-tag level-${p.difficulty.toLowerCase()}`}>
                  {words.levels[p.difficulty as "Easy" | "Medium" | "Hard"] ?? p.difficulty}
                </span>
                <span className="iv-duration">
                  {p.locked ? (
                    <span className="pm-lock">Premium</span>
                  ) : (
                    `${p.minutes} ${words.minutes}`
                  )}
                </span>
              </li>
            ))}
          </ol>
        </TopicGroup>
      ))}
      {groups.length === 0 && <p className="iv-empty">{words.empty}</p>}
    </LibraryIndex>
  );
}

/** One Python problem: the course's Python workspace, graded by the interview endpoints. */
export function PythonInterviewProblem({ id }: { id: string }) {
  const { list, error, retry } = useProblems();
  const [contentLang] = useContentLang();
  const [passed, pass] = usePasses();
  const run = useCallback(
    (code: string) => post<FunctionResult>("/api/python-interviews/run", { id, code }),
    [id],
  );
  const submit = useCallback(
    (code: string) => post<FunctionResult>("/api/python-interviews/grade", { id, code }),
    [id],
  );
  const solution = useCallback(
    () => post<PythonSolution>("/api/python-interviews/solution", { id }),
    [id],
  );
  if (!list) return <Loading error={error} retry={retry} />;
  const at = list.findIndex((p) => p.id === id);
  const problem = list[at];
  const library = hrefOf({ name: "practice", area: "interviews" });
  if (!problem)
    return (
      <main className="ui page iv-page">
        <h1>Problem not found.</h1>
        <a href={library}>Library</a>
      </main>
    );
  if (problem.locked)
    return (
      <main className="ui page iv-page">
        <nav className="crumbs" aria-label="Library">
          <a href={library}>Interviews</a>
          <span aria-hidden="true">/</span>
          <span>{topicOf(problem.topic, contentLang)}</span>
        </nav>
        <h1>{titleOf(problem, contentLang)}</h1>
        <PremiumGate what="problem" />
      </main>
    );
  const next = list[at + 1];
  return (
    // The SQL problem's frame (InterviewWorkspace): the course's practice workbench, full width.
    <main className="unit step-practice file-lesson iv-unit" lang="en">
      <header className="unit-head ui">
        <div className="unit-title">
          <nav className="crumbs" aria-label="Library">
            <a href={library}>Interviews</a>
            <span aria-hidden="true">/</span>
            <span>Python · {topicOf(problem.topic, contentLang)}</span>
          </nav>
          <h1 id="unit-title">{titleOf(problem, contentLang)}</h1>
        </div>
        <nav className="unit-back" aria-label="Library">
          <a className="btn btn-quiet btn-small" href={library}>
            ← Library
          </a>
        </nav>
      </header>
      <div className="unit-body">
        <section className="unit-column ui" aria-labelledby="unit-title">
          <div className="learn-body" data-content-system="v1" data-mode="practice">
            <div className="exercise-deck">
              <PythonFunctionWorkspace
                key={problem.id}
                item={problem.id}
                exercise={{ ...problem.exercise, title: titleOf(problem, contentLang) }}
                fn={problem.function}
                examples={problem.examples}
                solved={passed.includes(problem.id)}
                onSolved={() => pass(problem.id)}
                run={run}
                submit={submit}
                solution={solution}
                next={
                  next
                    ? {
                        label: "Next problem →",
                        go: () => {
                          window.location.hash = hrefOf({
                            name: "practice",
                            area: "interviews",
                            item: next.id,
                          }).slice(1);
                        },
                      }
                    : undefined
                }
              />
            </div>
          </div>
        </section>
      </div>
    </main>
  );
}
