import { useCallback } from "react";
import type { PythonSolution } from "../../content/adapters";
import type { PythonExercise } from "../../content/contract";
import type { ContentLang } from "../../content/lang";
import { PageActions } from "../PageActions";
import {
  type FunctionExample,
  type FunctionResult,
  type FunctionSpec,
  PythonFunctionWorkspace,
} from "../interviews/PythonFunctionWorkspace";
import { hrefOf } from "../router";
import "../../content/practice-editor.css";
import "../interviews/interviews.css";

/** A Data Engineer streaming problem (spec 066, phase 2): the Python interview workspace,
 *  graded by the track's endpoints, in the brief's language. Loaded only when one opens. */

type Text = { en: string; vi: string };
export interface StreamItem {
  id: string;
  level: "Junior" | "Middle" | "Senior";
  topic: string;
  title: Text;
  prompt: Text;
  function: FunctionSpec;
  starter: string;
  examples: FunctionExample[];
  hints: { en: string[]; vi: string[] };
}

const TONE = { Junior: "easy", Middle: "medium", Senior: "hard" } as const;
const say = (text: Text, lang: ContentLang) => text[lang] || text.en;

async function post<T>(url: string, body: unknown): Promise<T> {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    credentials: "same-origin",
    body: JSON.stringify(body),
  });
  const value = await response.json().catch(() => null);
  if (!response.ok) throw new Error(value?.detail?.message ?? "The request failed.");
  return value as T;
}

export function StreamProblem({
  item,
  lang,
  solved,
  onSolved,
  next,
}: {
  item: StreamItem;
  lang: ContentLang;
  solved: boolean;
  onSolved: () => void;
  next?: { id: string; title: string };
}) {
  const id = item.id;
  const run = useCallback(
    (code: string) => post<FunctionResult>(`/api/de-track/${id}/run`, { code }),
    [id],
  );
  const submit = useCallback(
    (code: string) => post<FunctionResult>(`/api/de-track/${id}/grade`, { code }),
    [id],
  );
  const solution = useCallback(async (): Promise<PythonSolution> => {
    const response = await fetch(`/api/de-track/${id}/answer`, { credentials: "same-origin" });
    if (!response.ok) throw new Error("The answer is not open yet.");
    const value = (await response.json()) as { code: string; explanation: Text };
    return { code: value.code, explanation: say(value.explanation, lang) };
  }, [id, lang]);
  const exercise: PythonExercise = {
    id,
    type: "python_code",
    title: say(item.title, lang),
    instructions: say(item.prompt, lang),
    difficulty: TONE[item.level],
    starter_code: item.starter,
    hints: item.hints[lang]?.length ? item.hints[lang] : item.hints.en,
    validation: { mode: "stdout" },
    stdin: "",
    public_examples: [],
  };
  const library = hrefOf({ name: "practice", area: "data-engineer" });
  return (
    <main className="unit step-practice file-lesson iv-unit" lang={lang}>
      <header className="unit-head ui">
        <div className="unit-title">
          <nav className="crumbs" aria-label="Library">
            <a href={library}>Data Engineer</a>
            <span aria-hidden="true">/</span>
            <span>Streaming · {item.topic}</span>
          </nav>
          <h1 id="unit-title">{say(item.title, lang)}</h1>
        </div>
        <div className="shell-heading-end">
          <nav className="unit-back" aria-label="Library">
            <a className="btn btn-quiet btn-small" href={library}>
              ← {lang === "vi" ? "Lộ trình" : "Track"}
            </a>
          </nav>
          <PageActions />
        </div>
      </header>
      <div className="unit-body">
        <section className="unit-column ui" aria-labelledby="unit-title">
          <div className="learn-body" data-content-system="v1" data-mode="practice">
            <div className="exercise-deck">
              <PythonFunctionWorkspace
                key={`${id}-${lang}`}
                item={id}
                levelLabel={item.level}
                exercise={exercise}
                fn={item.function}
                examples={item.examples}
                solved={solved}
                onSolved={onSolved}
                run={run}
                submit={submit}
                solution={solution}
                next={
                  next
                    ? {
                        label: `${next.title} →`,
                        go: () => {
                          window.location.hash = hrefOf({
                            name: "practice",
                            area: "data-engineer",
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
