import { type ReactNode, useCallback, useEffect, useMemo, useState } from "react";
import type { PythonSolution } from "../../content/adapters";
import type { PythonExercise } from "../../content/contract";
import { type ContentLang, useContentLang } from "../../content/lang";
import { PageActions, PageTitleRow } from "../PageActions";
import { LibrarySkeleton, WorkspaceSkeleton } from "../Skeleton";
import { fetchJsonCached } from "../apiCache";
import { PremiumGate } from "../premium/Premium";
import { useDebouncedValue } from "../useDebouncedValue";
import "../../content/practice-editor.css";
import { FilterSelect } from "../FilterSelect";
import { PASSED_KEY, PROGRESS_SYNCED, keepsProgress, progressChanged } from "../cloud";
import { hrefOf } from "../router";
import {
  LIBRARY_WORDS,
  LibraryIndex,
  ProblemRow,
  type Status,
  countStatuses,
  useLibraryFilters,
} from "./LibraryIndex";
import { NewProblemNotifications, orderNewProblems } from "./NewProblemNotifications";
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
  published_at?: string;
  title: string;
  topic: string;
  pattern: string;
  /** Vietnamese title and pattern line (datasets/interview_cases/titles_vi.json). */
  title_vi?: string;
  description_vi?: string;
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
const topicOf = (topic: string, lang: ContentLang) =>
  (lang === "vi" && (TOPICS_VI as Record<string, string>)[topic]) || topic;

async function problems(fresh = false): Promise<PythonProblem[]> {
  const value = await fetchJsonCached<{ problems: PythonProblem[] }>("/api/python-interviews", {
    fresh,
  });
  return value.problems;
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
  useEffect(() => {
    let live = true;
    setError("");
    problems(revision > 0).then(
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

function Loading({
  error,
  retry,
  workspace = false,
}: { error: string; retry: () => void; workspace?: boolean }) {
  const [lang] = useContentLang();
  if (!error) return workspace ? <WorkspaceSkeleton /> : <LibrarySkeleton />;
  return (
    <main className="ui page iv-page">
      <PageTitleRow>
        <h1>{lang === "vi" ? "Phỏng vấn Python" : "Python interviews"}</h1>
      </PageTitleRow>
      <div className="iv-loading">
        <p role="alert">{error}</p>
        <button className="btn" type="button" onClick={retry}>
          Retry
        </button>
      </div>
    </main>
  );
}

const fold = (text: string) =>
  text
    .normalize("NFD")
    .replace(/\p{Diacritic}/gu, "")
    .toLowerCase();

/** The Python problem library. */
export function PythonInterviewLibrary({
  switcher,
  topicContext,
  notificationUser,
}: { switcher: ReactNode; topicContext?: string; notificationUser?: string | null }) {
  const { list, error, retry } = useProblems();
  const [passed] = usePasses();
  const [contentLang] = useContentLang();
  const {
    filters: { query, topic, difficulty, status },
    updateFilters,
    pageOffset,
    setPageOffset,
  } = useLibraryFilters(topicContext);
  const debouncedQuery = useDebouncedValue(query, 150);
  const statusOf = (p: { id: string }): Status =>
    // A Python draft is not kept, so a problem is solved or not started (2026-12-02).
    passed.includes(p.id) ? "solved" : "todo";
  const needle = fold(debouncedQuery.trim());
  const { recent, newIds, ordered } = useMemo(() => orderNewProblems(list ?? []), [list]);
  const shown = useMemo(
    () =>
      ordered.filter((p) => {
        const pStatus: Status = passed.includes(p.id) ? "solved" : "todo";
        return (
          (!topic || p.topic === topic) &&
          (!difficulty || p.difficulty === difficulty) &&
          (!status || pStatus === status) &&
          fold(
            [
              p.title,
              p.title_vi ?? "",
              p.topic,
              topicOf(p.topic, "vi"),
              p.pattern,
              p.pattern_vi ?? "",
            ].join(" "),
          ).includes(needle)
        );
      }),
    [ordered, topic, difficulty, status, needle, passed],
  );
  const topics = useMemo(() => [...new Set((list ?? []).map((p) => p.topic))], [list]);
  if (!list) return <Loading error={error} retry={retry} />;
  const ui = contentLang;
  const words = LIBRARY_WORDS[ui];
  return (
    <LibraryIndex
      lang={ui}
      title={ui === "vi" ? "Phỏng vấn Python" : "Python interviews"}
      switcher={switcher}
      headerAction={
        notificationUser && (
          <NewProblemNotifications
            key={notificationUser}
            items={recent}
            lang={ui}
            user={notificationUser}
            titleOf={titleOf}
            topicOf={topicOf}
            onTopic={(topic) => updateFilters({ topic, query: "", difficulty: null, status: null })}
          />
        )
      }
      items={shown}
      pageOffset={pageOffset}
      onPageOffsetChange={setPageOffset}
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
              onChange={(event) => updateFilters({ query: event.target.value })}
            />
          </label>
          <FilterSelect
            fitViewport
            locale={ui}
            label={words.topics}
            allLabel={words.topics}
            countWord={words.topics}
            options={topics.map((id) => ({ id, label: topicOf(id, ui) }))}
            value={topic}
            onChange={(topic) => updateFilters({ topic })}
          />
          <FilterSelect
            fitViewport
            locale={ui}
            label={words.difficulty}
            allLabel={words.difficulty}
            countWord={words.difficulty}
            options={(["Easy", "Medium", "Hard"] as const).map((id) => ({
              id,
              label: words.levels[id],
              tag: `exercise-tag level-${id.toLowerCase()}`,
            }))}
            value={difficulty}
            onChange={(difficulty) => updateFilters({ difficulty })}
          />
        </>
      }
      counts={countStatuses(list, statusOf)}
      status={status}
      onStatusChange={(status) => updateFilters({ status })}
      tracksDrafts={false}
      renderRow={(p) => (
        <ProblemRow
          key={p.id}
          href={hrefOf({
            name: "practice",
            area: "interviews",
            item: p.id,
            topic: topic ?? undefined,
          })}
          title={titleOf(p, ui)}
          topic={topicOf(p.topic, ui)}
          difficulty={p.difficulty}
          locked={p.locked}
          isNew={newIds.has(p.id)}
          status={statusOf(p)}
          lang={ui}
        />
      )}
    />
  );
}

/** One Python problem: the course's Python workspace, graded by the interview endpoints. */
export function PythonInterviewProblem({
  id,
  topicContext,
}: { id: string; topicContext?: string }) {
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
  if (!list) return <Loading error={error} retry={retry} workspace />;
  const at = list.findIndex((p) => p.id === id);
  const problem = list[at];
  const library = hrefOf({ name: "practice", area: "interviews", topic: topicContext });
  if (!problem)
    return (
      <main className="ui page iv-page">
        <PageTitleRow>
          <h1>Problem not found.</h1>
        </PageTitleRow>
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
        <PageTitleRow>
          <h1>{titleOf(problem, contentLang)}</h1>
        </PageTitleRow>
        <PremiumGate what="problem" />
      </main>
    );
  const sameTopic = topicContext === problem.topic ? topicContext : undefined;
  const orderedProblems = sameTopic ? orderNewProblems(list).ordered : list;
  const currentIndex = orderedProblems.findIndex((item) => item.id === problem.id);
  const next = sameTopic
    ? orderedProblems.slice(currentIndex + 1).find((item) => item.topic === sameTopic)
    : list[at + 1];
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
          <div className="workspace-title-row">
            <PageActions placement="toolbar" />
            <h1 id="unit-title">{titleOf(problem, contentLang)}</h1>
          </div>
        </div>
        <div className="shell-heading-end">
          <nav className="unit-back" aria-label="Library">
            <a className="btn btn-quiet btn-small" href={library}>
              ← Library
            </a>
          </nav>
          <PageActions placement="account" />
        </div>
      </header>
      <div className="unit-body">
        <section className="unit-column ui" aria-labelledby="unit-title">
          <div className="learn-body" data-content-system="v1" data-mode="practice">
            <div className="exercise-deck">
              <PythonFunctionWorkspace
                key={problem.id}
                item={problem.id}
                exercise={{
                  ...problem.exercise,
                  title: titleOf(problem, contentLang),
                  instructions:
                    (contentLang === "vi" && problem.description_vi) ||
                    problem.exercise.instructions,
                }}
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
                            topic: sameTopic,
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
