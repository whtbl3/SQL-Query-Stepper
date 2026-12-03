import { Suspense, lazy, useEffect, useMemo, useState } from "react";
import { Verdict } from "../../content/Verdict";
import { type ContentLang, useContentLang } from "../../content/lang";
import { ChalkGate } from "../ChalkGate";
import { ChalkIcon } from "../Dashboard";
import { PageActions, PageTitleRow } from "../PageActions";
import { PracticeHero } from "../PracticeHero";
import { type Earned, announceEarned, earnedText } from "../rewards";
import { hrefOf } from "../router";
import type { StreamItem } from "./StreamProblem";
import "../practice.css";

// The streaming workspace carries the code editor: it loads when a streaming problem opens.
const StreamProblem = lazy(() =>
  import("./StreamProblem").then((m) => ({ default: m.StreamProblem })),
);
import "./detrack.css";

/** The Data Engineer track (spec 066): questions by level, checked on the server. The page
 *  never holds an answer it has not earned: the catalog carries none, a right answer brings
 *  its explanation, and "Show answer" costs chalk unless the question is solved. */

type Text = { en: string; vi: string };
type Level = "Junior" | "Middle" | "Senior";
type Kind = "mcq" | "matching" | "ordering" | "streaming";
export interface Item {
  id: string;
  kind: Kind;
  level: Level;
  topic: string;
  title: Text;
  prompt: Text;
  options?: Text[];
  multiple?: boolean;
  left?: Text[];
  right?: Text[];
  steps?: Text[];
}
interface Catalog {
  levels: Level[];
  items: Item[];
  solved: string[];
}
interface Checked {
  correct: boolean;
  placed?: number;
  total?: number;
  explain?: Text;
  earned?: Earned;
}
interface Answer {
  correct?: number[];
  pairs?: number[];
  order?: number[];
  explain: Text;
}

const LEVELS: Level[] = ["Junior", "Middle", "Senior"];
const LEVEL_KEY = "chalkline.de-track.level";
// The level tags share the interview library's colours (2026-11-28).
const TONE: Record<Level, string> = { Junior: "easy", Middle: "medium", Senior: "hard" };
const KIND_NAME: Record<Kind, Text> = {
  mcq: { en: "Multiple choice", vi: "Trắc nghiệm" },
  matching: { en: "Matching", vi: "Nối cặp" },
  ordering: { en: "Ordering", vi: "Sắp thứ tự" },
  streaming: { en: "Streaming code", vi: "Code streaming" },
};
const LETTERS = "ABCDEFGH";
const library = hrefOf({ name: "practice", area: "data-engineer" });
const itemHref = (id: string) => hrefOf({ name: "practice", area: "data-engineer", item: id });

const say = (text: Text | undefined, lang: ContentLang) => (text ? text[lang] || text.en : "");

let request: Promise<Catalog> | null = null;
function load(fresh = false): Promise<Catalog> {
  if (fresh || !request)
    request = fetch("/api/de-track", { credentials: "same-origin" }).then((r) => {
      if (!r.ok) throw new Error("The track could not load.");
      return r.json() as Promise<Catalog>;
    });
  return request;
}

export function DeTrackPage({ itemId }: { itemId?: string }) {
  const [catalog, setCatalog] = useState<Catalog | null>(null);
  const [failed, setFailed] = useState("");
  const [lang] = useContentLang();
  useEffect(() => {
    let live = true;
    load()
      .then((c) => live && setCatalog(c))
      .catch((e: Error) => live && setFailed(e.message));
    return () => {
      live = false;
    };
  }, []);
  useEffect(() => {
    const item = catalog?.items.find((i) => i.id === itemId);
    document.title = item ? `Chalkline | ${say(item.title, lang)}` : "Chalkline | Data Engineer";
  }, [catalog, itemId, lang]);
  if (failed)
    return (
      <main className="ui page de-page">
        <PageTitleRow>
          <h1>Data Engineer</h1>
        </PageTitleRow>
        <p className="meta">{failed}</p>
      </main>
    );
  if (!catalog) return <main className="ui page de-page" aria-busy="true" />;
  const solve = (id: string) =>
    setCatalog((c) => (c && !c.solved.includes(id) ? { ...c, solved: [...c.solved, id] } : c));
  if (itemId) {
    const item = catalog.items.find((i) => i.id === itemId);
    if (!item)
      return (
        <main className="ui page de-page">
          <PageTitleRow>
            <h1>Question not found.</h1>
          </PageTitleRow>
          <a href={library}>Back to the Data Engineer track</a>
        </main>
      );
    if (item.kind === "streaming") {
      const level = catalog.items.filter((i) => i.level === item.level);
      const after = level[level.findIndex((i) => i.id === item.id) + 1];
      return (
        <Suspense fallback={<main className="ui page" aria-busy="true" />}>
          <StreamProblem
            key={item.id}
            item={item as unknown as StreamItem}
            lang={lang}
            solved={catalog.solved.includes(item.id)}
            onSolved={() => {
              solve(item.id);
              void load(true);
            }}
            next={after ? { id: after.id, title: say(after.title, lang) } : undefined}
          />
        </Suspense>
      );
    }
    return (
      <Question
        key={item.id}
        item={item}
        catalog={catalog}
        lang={lang}
        solved={catalog.solved.includes(item.id)}
        onSolved={() => solve(item.id)}
      />
    );
  }
  return <Track catalog={catalog} lang={lang} />;
}

function storedLevel(): Level {
  try {
    const value = localStorage.getItem(LEVEL_KEY);
    if (LEVELS.includes(value as Level)) return value as Level;
  } catch {
    /* No storage: start at Junior. */
  }
  return "Junior";
}

/** The library: a level at a time, its questions grouped by topic. */
function Track({ catalog, lang }: { catalog: Catalog; lang: ContentLang }) {
  const [level, setLevel] = useState<Level>(storedLevel);
  const [kind, setKind] = useState<Kind | null>(null);
  const pick = (next: Level) => {
    setLevel(next);
    try {
      localStorage.setItem(LEVEL_KEY, next);
    } catch {
      /* Kept for this visit. */
    }
  };
  const solved = new Set(catalog.solved);
  const shown = catalog.items.filter((i) => i.level === level && (!kind || i.kind === kind));
  const topics = [...new Set(shown.map((i) => i.topic))].sort();
  const vi = lang === "vi";
  return (
    <main className="ui page practice-page de-page">
      <PracticeHero
        title="Data Engineer."
        accent={vi ? "Từ Junior tới Senior." : "From Junior to Senior."}
        lead={
          vi
            ? "Những câu hỏi về batch, streaming, Spark, data modeling và vận hành pipeline hay gặp khi phỏng vấn. Server chấm, trả lời đúng thì được phấn."
            : "The batch, streaming, Spark, data modeling and pipeline-operations questions that interviews keep asking. Checked on the server; right answers earn chalk."
        }
        process={
          vi
            ? ["Chọn cấp độ của bạn", "Trả lời, server chấm", "Nhận phấn, mở đáp án"]
            : ["Pick your level", "Answer; the server checks it", "Earn chalk, open answers"]
        }
      >
        <p className="de-counts">
          <b>{catalog.items.length}</b> {vi ? "bài" : "exercises"} · <b>{solved.size}</b>{" "}
          {vi ? "đã làm đúng" : "solved"}
        </p>
      </PracticeHero>
      <section className="de-library" aria-labelledby="de-library-title">
        <h2 id="de-library-title" className="visually-hidden">
          {vi ? "Câu hỏi" : "Questions"}
        </h2>
        <div className="de-levels" role="tablist" aria-label={vi ? "Cấp độ" : "Level"}>
          {LEVELS.map((l) => {
            const all = catalog.items.filter((i) => i.level === l);
            const done = all.filter((i) => solved.has(i.id)).length;
            return (
              <button
                key={l}
                type="button"
                role="tab"
                aria-selected={level === l}
                className={`de-level tone-${TONE[l]}`}
                onClick={() => pick(l)}
              >
                <strong>{l}</strong>
                <span>
                  {done}/{all.length}
                </span>
                <span className="de-level-bar" aria-hidden="true">
                  <span style={{ width: `${all.length ? (done / all.length) * 100 : 0}%` }} />
                </span>
              </button>
            );
          })}
        </div>
        <nav className="de-kinds" aria-label={vi ? "Dạng câu hỏi" : "Kind"}>
          <button type="button" aria-pressed={!kind} onClick={() => setKind(null)}>
            {vi ? "Tất cả" : "All"}
          </button>
          {(["mcq", "matching", "ordering", "streaming"] as Kind[]).map((k) => (
            <button key={k} type="button" aria-pressed={kind === k} onClick={() => setKind(k)}>
              {say(KIND_NAME[k], lang)}
            </button>
          ))}
        </nav>
        {topics.map((topic) => (
          <section key={topic} className="de-topic" aria-label={topic}>
            <h3>{topic}</h3>
            <ul>
              {shown
                .filter((i) => i.topic === topic)
                .map((i) => (
                  <li key={i.id}>
                    <a href={itemHref(i.id)} data-solved={solved.has(i.id) || undefined}>
                      <span className="de-mark" aria-hidden="true">
                        {solved.has(i.id) ? "✓" : ""}
                      </span>
                      <span className="de-row-title">{say(i.title, lang)}</span>
                      <span className="de-kind">{say(KIND_NAME[i.kind], lang)}</span>
                      {solved.has(i.id) && (
                        <span className="visually-hidden">{vi ? "Đã làm đúng" : "Solved"}</span>
                      )}
                    </a>
                  </li>
                ))}
            </ul>
          </section>
        ))}
        <p className="de-next meta">
          {vi
            ? "Sắp có: bài Spark batch, data modeling, debug và thiết kế hệ thống."
            : "Coming next: Spark batch problems, data modeling, debugging and system design."}
        </p>
      </section>
    </main>
  );
}

/** One question: answer it, check it on the server, or open its answer with chalk. */
function Question({
  item,
  catalog,
  lang,
  solved,
  onSolved,
}: {
  item: Item;
  catalog: Catalog;
  lang: ContentLang;
  solved: boolean;
  onSolved: () => void;
}) {
  const vi = lang === "vi";
  const [choice, setChoice] = useState<number[]>([]);
  const [pairs, setPairs] = useState<(number | null)[]>(() => (item.left ?? []).map(() => null));
  const [order, setOrder] = useState<number[]>(() => (item.steps ?? []).map((_, i) => i));
  const [checked, setChecked] = useState<Checked | null>(null);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState("");
  const [answer, setAnswer] = useState<Answer | null>(null);
  const siblings = useMemo(
    () => catalog.items.filter((i) => i.level === item.level),
    [catalog.items, item.level],
  );
  const at = siblings.findIndex((i) => i.id === item.id);
  const previous = siblings[at - 1];
  const next = siblings[at + 1];
  const ready =
    item.kind === "mcq"
      ? choice.length > 0
      : item.kind === "matching"
        ? pairs.every((p) => p !== null) && new Set(pairs).size === pairs.length
        : true;
  const edited = () => {
    setChecked(null);
    setProblem("");
  };

  async function check() {
    setBusy(true);
    setProblem("");
    try {
      const body =
        item.kind === "mcq" ? { choice } : item.kind === "matching" ? { pairs } : { order };
      const response = await fetch(`/api/de-track/${item.id}/check`, {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      const value = await response.json();
      if (!response.ok) throw new Error(value?.detail?.message ?? "The check failed.");
      setChecked(value as Checked);
      if (value.correct) {
        onSolved();
        announceEarned(value.earned);
        void load(true);
      }
    } catch (error) {
      setProblem(error instanceof Error ? error.message : String(error));
    } finally {
      setBusy(false);
    }
  }

  async function reveal() {
    const response = await fetch(`/api/de-track/${item.id}/answer`, { credentials: "same-origin" });
    if (response.ok) setAnswer((await response.json()) as Answer);
    else setProblem(vi ? "Chưa mở được đáp án." : "The answer could not be opened.");
  }

  const move = (from: number, to: number) => {
    if (to < 0 || to >= order.length) return;
    const nextOrder = [...order];
    [nextOrder[from], nextOrder[to]] = [nextOrder[to], nextOrder[from]];
    setOrder(nextOrder);
    edited();
  };

  return (
    <main className="ui page de-page de-question">
      <header className="unit-head de-head">
        <div className="unit-title">
          <nav className="crumbs" aria-label="Breadcrumb">
            <a href={library}>Data Engineer</a>
            <span aria-hidden="true">/</span>
            <span>{item.topic}</span>
          </nav>
          <h1>{say(item.title, lang)}</h1>
          <p className="de-chips">
            <span className={`exercise-tag level-${TONE[item.level]}`}>{item.level}</span>
            <span className="de-kind">{say(KIND_NAME[item.kind], lang)}</span>
            {solved && <span className="exercise-tag done">{vi ? "Đã làm đúng" : "Solved"}</span>}
          </p>
        </div>
        <div className="shell-heading-end">
          <nav className="unit-back" aria-label={vi ? "Thư viện" : "Library"}>
            <a className="btn btn-quiet btn-small" href={library}>
              ← {vi ? "Lộ trình" : "Track"}
            </a>
          </nav>
          <PageActions />
        </div>
      </header>

      <section className="de-card" aria-labelledby="de-prompt">
        <p id="de-prompt" className="de-prompt">
          {say(item.prompt, lang)}
        </p>

        {item.kind === "mcq" && (
          <fieldset className="de-options">
            <legend className="visually-hidden">{vi ? "Các lựa chọn" : "Options"}</legend>
            {item.options?.map((option, i) => {
              const on = choice.includes(i);
              const right = answer?.correct?.includes(i);
              return (
                <label
                  key={option.en}
                  className="de-option"
                  data-on={on || undefined}
                  data-right={right || undefined}
                >
                  <input
                    type={item.multiple ? "checkbox" : "radio"}
                    name={item.id}
                    checked={on}
                    onChange={() => {
                      setChoice((before) =>
                        item.multiple
                          ? before.includes(i)
                            ? before.filter((c) => c !== i)
                            : [...before, i]
                          : [i],
                      );
                      edited();
                    }}
                  />
                  <span className="de-letter">{LETTERS[i]}</span>
                  <span>{say(option, lang)}</span>
                </label>
              );
            })}
          </fieldset>
        )}

        {item.kind === "matching" && (
          <div className="de-matching">
            <ol className="de-right" aria-label={vi ? "Các lựa chọn bên phải" : "Right-hand items"}>
              {item.right?.map((r, i) => (
                <li key={r.en}>
                  <span className="de-letter">{LETTERS[i]}</span>
                  <span>{say(r, lang)}</span>
                </li>
              ))}
            </ol>
            <ul className="de-left">
              {item.left?.map((l, i) => {
                const taken = new Set(pairs.filter((p, j) => p !== null && j !== i));
                return (
                  <li key={l.en} data-right={answer?.pairs ? true : undefined}>
                    <label>
                      <span>{say(l, lang)}</span>
                      <select
                        value={pairs[i] ?? ""}
                        onChange={(event) => {
                          const value =
                            event.target.value === "" ? null : Number(event.target.value);
                          setPairs((before) => before.map((p, j) => (j === i ? value : p)));
                          edited();
                        }}
                      >
                        <option value="">—</option>
                        {item.right?.map((r, k) => (
                          <option key={r.en} value={k} disabled={taken.has(k)}>
                            {LETTERS[k]}
                          </option>
                        ))}
                      </select>
                    </label>
                    {answer?.pairs && (
                      <span className="de-answer-mark">→ {LETTERS[answer.pairs[i]]}</span>
                    )}
                  </li>
                );
              })}
            </ul>
          </div>
        )}

        {item.kind === "ordering" && (
          <ol className="de-steps">
            {order.map((step, position) => (
              <li key={item.steps?.[step]?.en}>
                <span className="de-position">{position + 1}</span>
                <span className="de-step-text">{say(item.steps?.[step], lang)}</span>
                <span className="de-step-move">
                  <button
                    type="button"
                    className="btn btn-quiet btn-small"
                    aria-label={vi ? "Lên" : "Move up"}
                    disabled={position === 0}
                    onClick={() => move(position, position - 1)}
                  >
                    ↑
                  </button>
                  <button
                    type="button"
                    className="btn btn-quiet btn-small"
                    aria-label={vi ? "Xuống" : "Move down"}
                    disabled={position === order.length - 1}
                    onClick={() => move(position, position + 1)}
                  >
                    ↓
                  </button>
                </span>
              </li>
            ))}
          </ol>
        )}

        <div className="de-actions">
          <button
            type="button"
            className="btn btn-primary"
            disabled={busy || !ready}
            onClick={() => void check()}
          >
            {busy ? (vi ? "Đang chấm…" : "Checking…") : vi ? "Kiểm tra" : "Check"}
          </button>
          {item.multiple && (
            <span className="meta">
              {vi ? "Có thể có nhiều đáp án đúng." : "More than one may be right."}
            </span>
          )}
          {checked && (
            <Verdict
              status={checked.correct ? "correct" : "incorrect"}
              label={checked.correct ? (vi ? "Đúng" : "Right") : vi ? "Chưa đúng" : "Not quite"}
              detail={
                checked.total !== undefined && !checked.correct
                  ? vi
                    ? `${checked.placed}/${checked.total} đúng vị trí`
                    : `${checked.placed} of ${checked.total} in place`
                  : undefined
              }
            />
          )}
          {checked?.correct && checked.earned && (
            <span className="chalk-earned">
              <ChalkIcon size={14} /> {earnedText(checked.earned)}
            </span>
          )}
        </div>
        {problem && (
          <p className="meta" role="alert">
            {problem}
          </p>
        )}

        {(checked?.correct ? checked.explain : answer?.explain) && (
          <div className="de-explain">
            <strong>{vi ? "Giải thích" : "Why"}</strong>
            {answer?.order && (
              <ol>
                {answer.order.map((i) => (
                  <li key={i}>{say(item.steps?.[i], lang)}</li>
                ))}
              </ol>
            )}
            <p>{say(checked?.correct ? checked.explain : answer?.explain, lang)}</p>
          </div>
        )}
        {!checked?.correct && !answer && (
          <div className="de-gate">
            <ChalkGate
              item={item.id}
              what="solution"
              label={vi ? "Xem đáp án" : "Show answer"}
              onOpen={() => void reveal()}
            />
          </div>
        )}
      </section>

      <nav className="de-pager" aria-label={vi ? "Câu khác" : "Other questions"}>
        {previous ? (
          <a className="btn btn-quiet btn-small" href={itemHref(previous.id)}>
            ← {say(previous.title, lang)}
          </a>
        ) : (
          <span />
        )}
        {next && (
          <a className="btn btn-small" href={itemHref(next.id)}>
            {say(next.title, lang)} →
          </a>
        )}
      </nav>
    </main>
  );
}
