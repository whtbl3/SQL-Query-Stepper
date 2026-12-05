import { useEffect, useState } from "react";
import { type ContentLang, useContentLang } from "../../content/lang";
import { CaseQuestion } from "./CaseQuestion";
import { Hints, LEVEL_CLASS, Notes } from "./Notes";
import { type Answer, Rich, type SysItem, type Text, type Verdict, check, pick } from "./content";
import { type Strings, UI } from "./strings";

export type QuestionLayout = "list" | "workspace";

/** Where "Next" goes from the workspace's result bar. */
export type NextLink = { href: string; label: string };

export function Question(props: {
  item: SysItem;
  index: number;
  onRight: (id: string) => void;
  /** "workspace": the question on its own page (2026-12-03). */
  layout?: QuestionLayout;
  next?: NextLink;
}) {
  return props.item.kind === "case" ? <CaseQuestion {...props} /> : <OneQuestion {...props} />;
}

function OneQuestion({
  item,
  index,
  onRight,
  layout = "list",
  next,
}: {
  item: SysItem;
  index: number;
  onRight: (id: string) => void;
  layout?: QuestionLayout;
  next?: NextLink;
}) {
  const [lang] = useContentLang();
  const t = UI[lang];
  const p = (text: Text | undefined) => pick(text, lang);
  const count = item.options?.length ?? item.steps?.length ?? item.left?.length ?? 0;
  const [choice, setChoice] = useState<number[]>([]);
  const [order, setOrder] = useState<number[]>(() => Array.from({ length: count }, (_, i) => i));
  const [pairs, setPairs] = useState<(number | null)[]>(() => Array(count).fill(null));
  const [verdict, setVerdict] = useState<Verdict | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(false);

  const filled = pairs.every((v) => v !== null);
  const distinct =
    new Set(pairs.filter((v) => v !== null)).size === pairs.filter((v) => v !== null).length;
  const ready =
    item.kind === "single" || item.kind === "multi"
      ? choice.length > 0
      : item.kind === "matching"
        ? filled && distinct
        : true;

  async function submit() {
    setBusy(true);
    setError(false);
    const body =
      item.kind === "ordering" ? { order } : item.kind === "matching" ? { pairs } : { choice };
    try {
      const result = await check(item.id, body);
      setVerdict(result);
      if (result.correct) onRight(item.id);
    } catch {
      setError(true);
    } finally {
      setBusy(false);
    }
  }

  function reset() {
    setVerdict(null);
    setChoice([]);
    setOrder(Array.from({ length: count }, (_, i) => i));
    setPairs(Array(count).fill(null));
  }

  const move = (at: number, by: number) =>
    setOrder((list) => {
      const next = [...list];
      [next[at], next[at + by]] = [next[at + by], next[at]];
      return next;
    });

  const done = verdict !== null;
  const status = !verdict
    ? null
    : verdict.correct
      ? "right"
      : verdict.score > 0
        ? "partly"
        : "wrong";

  // Keys in the workspace (2026-12-04): A–D (or 1–4) pick, Enter checks, then Enter goes on.
  useEffect(() => {
    if (layout !== "workspace") return;
    const onKey = (event: KeyboardEvent) => {
      if (event.metaKey || event.ctrlKey || event.altKey) return;
      const target = event.target as HTMLElement | null;
      if (target?.closest("input, select, textarea, [contenteditable]")) return;
      if (event.key === "Enter") {
        if (target?.closest("button, a, summary")) return;
        if (done && next) window.location.assign(next.href);
        else if (!done && ready && !busy) void submit();
        return;
      }
      const options = item.options;
      if (done || !options || (item.kind !== "single" && item.kind !== "multi")) return;
      const key = event.key.toLowerCase();
      const i = /^[1-9]$/.test(key)
        ? Number(key) - 1
        : key.length === 1
          ? key.charCodeAt(0) - 97
          : -1;
      if (i < 0 || i >= options.length) return;
      event.preventDefault();
      setChoice((list) =>
        item.kind === "single"
          ? [i]
          : list.includes(i)
            ? list.filter((c) => c !== i)
            : [...list, i],
      );
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });

  const head = (
    <header className="sys-q-head">
      <span className="sys-q-no">{String(index + 1).padStart(2, "0")}</span>
      <span className="sys-q-kind">{t[item.kind]}</span>
      <span className={`sys-q-level ${LEVEL_CLASS[item.level]}`}>{item.level}</span>
      <span className="sys-q-min">
        {item.minutes} {t.min}
      </span>
    </header>
  );
  const prompt = (
    <div id={`${item.id}-title`}>
      <Rich text={p(item.prompt)} className="sys-q-prompt" />
    </div>
  );
  const answer = (
    <>
      {(item.kind === "single" || item.kind === "multi") && item.options && (
        <ul className="sys-options">
          {item.options.map((option, i) => {
            const picked = choice.includes(i);
            const isRight = verdict?.answer.correct?.includes(i);
            // A right option left unpicked in a "pick all" question: shown apart from the
            // right picks, so a partly right answer says what was missing (2026-12-04).
            const missed = done && Boolean(isRight) && !picked && item.kind === "multi";
            return (
              // biome-ignore lint/suspicious/noArrayIndexKey: fixed text, never reordered
              <li key={i}>
                <button
                  type="button"
                  className={`sys-option${picked ? " is-picked" : ""}${done ? (isRight ? " is-answer" : picked ? " is-miss" : "") : ""}${missed ? " is-missed" : ""}`}
                  aria-pressed={picked}
                  disabled={done}
                  onClick={() =>
                    setChoice((list) =>
                      item.kind === "single"
                        ? [i]
                        : list.includes(i)
                          ? list.filter((c) => c !== i)
                          : [...list, i],
                    )
                  }
                >
                  <span className="sys-mark" aria-hidden="true">
                    {item.kind === "single" ? "" : picked ? "✓" : ""}
                  </span>
                  <span className="sys-letter">{String.fromCharCode(65 + i)}</span>
                  <Rich text={p(option)} className="sys-option-text" />
                </button>
                {verdict && (
                  <Why
                    text={p(verdict.answer.why[i])}
                    right={Boolean(isRight)}
                    picked={picked}
                    missed={missed}
                    t={t}
                  />
                )}
              </li>
            );
          })}
        </ul>
      )}

      {item.kind === "ordering" && item.steps && !done && (
        <ol className="sys-steps">
          {order.map((step, at) => (
            <li key={step}>
              <span className="sys-step-no">{at + 1}</span>
              <Rich text={p(item.steps?.[step])} className="sys-step-text" />
              <span className="sys-step-move">
                <button
                  type="button"
                  aria-label={t.up}
                  disabled={at === 0}
                  onClick={() => move(at, -1)}
                >
                  ↑
                </button>
                <button
                  type="button"
                  aria-label={t.down}
                  disabled={at === order.length - 1}
                  onClick={() => move(at, 1)}
                >
                  ↓
                </button>
              </span>
            </li>
          ))}
        </ol>
      )}

      {item.kind === "matching" && item.left && item.right && !done && (
        <div className="sys-pairs">
          {item.left.map((left, i) => (
            // biome-ignore lint/suspicious/noArrayIndexKey: fixed text, never reordered
            <label key={i} className="sys-pair">
              <Rich text={p(left)} className="sys-pair-left" />
              <select
                value={pairs[i] ?? ""}
                onChange={(event) => {
                  const value = event.target.value === "" ? null : Number(event.target.value);
                  setPairs((list) => list.map((v, j) => (j === i ? value : v)));
                }}
              >
                <option value="">{t.choose}</option>
                {item.right?.map((right, j) => (
                  // biome-ignore lint/suspicious/noArrayIndexKey: fixed text, never reordered
                  <option key={j} value={j}>
                    {p(right)}
                  </option>
                ))}
              </select>
            </label>
          ))}
          {filled && !distinct && <p className="sys-note">{t.distinct}</p>}
        </div>
      )}
    </>
  );
  const actions = !done && (
    <div className="sys-actions">
      <button type="button" className="sys-submit" disabled={!ready || busy} onClick={submit}>
        {t.submit}
      </button>
      {error && <span className="sys-note">{t.failed}</span>}
    </div>
  );
  const hints = !done && <Hints hints={item.hints} lang={lang} />;
  const explained = verdict && (
    <Explained
      item={item}
      verdict={verdict}
      order={order}
      pairs={pairs}
      lang={lang}
      status={status ?? "wrong"}
      onAgain={reset}
    />
  );
  const className = `sys-q${status ? ` is-${status}` : ""}`;

  // One column (owner's pick, 2026-12-04): the brief, the options, Check with the hints
  // beside it, then the explanation, all in one reading width; the old two panes left most
  // of the brief side empty for a three-line question.
  // Two panes in one card, as in the case workspace and the SQL and Python practice
  // (owner, 2026-12-04): the brief on the left (the explanation joins it after Check), the
  // options on the right, and Check, the hints, then the verdict and Next in the footer.
  if (layout === "workspace")
    return (
      <article className={`${className} sys-ws sys-cw sys-qw`} aria-labelledby={`${item.id}-title`}>
        <header className="sys-cw-head">
          <div>
            <WorkspaceMeta item={item} label={t[item.kind]} min={t.min} />
            <h1 className="sys-ws-title">{p(item.title)}</h1>
          </div>
        </header>
        <div className="sys-cw-body">
          <aside className="sys-cw-brief">
            <h4>{t.context}</h4>
            {prompt}
            {explained}
          </aside>
          <section className="sys-cw-decision" aria-label={t.yourAnswer}>
            <p className="sys-cw-kicker">
              {t.yourAnswer}
              <span>{t[item.kind]}</span>
            </p>
            {answer}
          </section>
        </div>
        <footer className="sys-cw-foot">
          {verdict ? (
            <ResultLine
              item={item}
              verdict={verdict}
              status={status ?? "wrong"}
              lang={lang}
              next={next}
              onAgain={reset}
            />
          ) : (
            <>
              {hints}
              <span className="sys-qw-keys">A–D · Enter</span>
              {error && <span className="sys-note">{t.failed}</span>}
              <button
                type="button"
                className="sys-submit"
                disabled={!ready || busy}
                onClick={submit}
              >
                {t.submit}
              </button>
            </>
          )}
        </footer>
      </article>
    );

  return (
    <article className={className} aria-labelledby={`${item.id}-title`}>
      {head}
      {prompt}
      {answer}
      {hints}
      {actions}
      {explained}
    </article>
  );
}

/** "MIDDLE · Single choice · 5 min", above a workspace brief. */
export function WorkspaceMeta({ item, label, min }: { item: SysItem; label: string; min: string }) {
  return (
    <p className="sys-ws-meta">
      <span className={`sys-ws-level ${LEVEL_CLASS[item.level]}`}>{item.level}</span>
      <span>{label}</span>
      <span>
        {item.minutes} {min}
      </span>
    </p>
  );
}

function Why({
  text,
  right,
  picked,
  missed,
  t,
}: { text: string; right: boolean; picked: boolean; missed: boolean; t: Strings }) {
  return (
    <div className={`sys-why${right ? " is-answer" : ""}${missed ? " is-missed" : ""}`}>
      {picked && <span className="sys-why-pick">{t.yourPick}</span>}
      {missed && <span className="sys-why-pick is-missed">{t.missed}</span>}
      <Rich text={text} />
    </div>
  );
}

function Explained({
  item,
  verdict,
  order,
  pairs,
  lang,
  status,
  onAgain,
}: {
  item: SysItem;
  verdict: Verdict;
  order: number[];
  pairs: (number | null)[];
  lang: ContentLang;
  status: "right" | "partly" | "wrong";
  onAgain: () => void;
}) {
  const t = UI[lang];
  const p = (text: Text | undefined) => pick(text, lang);
  const a: Answer = verdict.answer;
  const brokenBefore = new Map((verdict.broken ?? []).map(([before, after]) => [before, after]));
  return (
    <div className="sys-explained" aria-live="polite">
      <p className={`sys-verdict is-${status}`}>
        <strong>{t[status]}</strong>
        {item.kind !== "single" && <span>{Math.round(verdict.score * 100)}%</span>}
        {verdict.earned && (
          <span className="sys-earned">{t.earned(verdict.earned.xp, verdict.earned.chalk)}</span>
        )}
      </p>

      {item.kind === "ordering" && item.steps && a.solution && (
        <section>
          <h4>{t.order}</h4>
          <ol className="sys-steps is-solution">
            {a.solution.map((step, at) => {
              const mine = order.indexOf(step);
              const after = brokenBefore.get(step);
              return (
                <li key={step} className={mine === at ? "is-same" : undefined}>
                  <span className="sys-step-no">{at + 1}</span>
                  <div className="sys-step-text">
                    <Rich text={p(item.steps?.[step])} />
                    <Rich text={p(a.why[step])} className="sys-step-why" />
                    {after !== undefined && (
                      <p className="sys-broken">
                        {t.broken} «{p(item.steps?.[after]).slice(0, 60)}…»
                      </p>
                    )}
                  </div>
                </li>
              );
            })}
          </ol>
        </section>
      )}

      {item.kind === "matching" && item.left && item.right && a.solution && (
        <section>
          <h4>{t.pairs}</h4>
          <ul className="sys-pair-solution">
            {item.left.map((left, i) => {
              const want = a.solution?.[i] ?? -1;
              const mine = pairs[i] ?? -1;
              const ok = mine === want;
              return (
                // biome-ignore lint/suspicious/noArrayIndexKey: fixed text, never reordered
                <li key={i} className={ok ? "is-same" : "is-miss"}>
                  <Rich text={p(left)} className="sys-pair-left" />
                  <strong>→ {p(item.right?.[want])}</strong>
                  {!ok && mine >= 0 && (
                    <span className="sys-why-pick">
                      {t.yourPick}: {p(item.right?.[mine])}
                    </span>
                  )}
                  <Rich text={p(a.why[i])} className="sys-step-why" />
                </li>
              );
            })}
          </ul>
        </section>
      )}

      <Notes answer={a} lang={lang} />
      <button type="button" className="sys-again" onClick={onAgain}>
        {t.again}
      </button>
    </div>
  );
}

/** After Check, in the workspace footer (2026-12-04): the verdict, the right letters,
 *  "Try again" and "Next". */
function ResultLine({
  item,
  verdict,
  status,
  lang,
  next,
  onAgain,
}: {
  item: SysItem;
  verdict: Verdict;
  status: "right" | "partly" | "wrong";
  lang: ContentLang;
  next?: NextLink;
  onAgain: () => void;
}) {
  const t = UI[lang];
  const letters = (verdict.answer.correct ?? []).map((i) => String.fromCharCode(65 + i)).join(", ");
  return (
    <>
      <output className={`sys-qw-result is-${status}`}>
        <span className="sys-qw-icon" aria-hidden="true">
          {status === "right" ? "✓" : status === "partly" ? "~" : "✕"}
        </span>
        <strong>{t[status]}</strong>
        {item.kind !== "single" && <span>{Math.round(verdict.score * 100)}%</span>}
        {status !== "right" && letters && (
          <span>
            {t.answerIs} {letters}
          </span>
        )}
        {verdict.earned && (
          <span className="sys-earned">{t.earned(verdict.earned.xp, verdict.earned.chalk)}</span>
        )}
      </output>
      <button type="button" className="sys-cw-link" onClick={onAgain}>
        {t.again}
      </button>
      {next && (
        <a className="sys-qw-next" href={next.href}>
          {next.label} →
        </a>
      )}
    </>
  );
}
