import { useState } from "react";
import { type ContentLang, useContentLang } from "../../content/lang";
import { type Answer, Rich, type SysItem, type Text, type Verdict, check, pick } from "./content";

const UI = {
  vi: {
    single: "Chọn 1 đáp án",
    multi: "Chọn tất cả đáp án đúng",
    ordering: "Sắp xếp thứ tự",
    matching: "Nối cặp",
    submit: "Kiểm tra",
    again: "Làm lại",
    right: "Chính xác",
    partly: "Đúng một phần",
    wrong: "Chưa đúng",
    up: "Lên",
    down: "Xuống",
    choose: "Chọn…",
    distinct: "Mỗi lựa chọn bên phải chỉ dùng một lần.",
    failed: "Không kiểm tra được, thử lại sau.",
    why: "Giải thích",
    tradeoff: "Trade-off",
    changes: "Khi nào đáp án thay đổi",
    follow: "Người phỏng vấn sẽ hỏi tiếp",
    spoken: "Cách trả lời khi phỏng vấn (khoảng 30 giây)",
    pitfalls: "Lỗi thường gặp",
    yourPick: "Bạn chọn",
    order: "Thứ tự đúng",
    broken: "Bước này phải đứng trước bước",
    pairs: "Cặp đúng",
    earned: (xp: number, chalk: number) => `+${xp} XP · +${chalk} chalk`,
    min: "phút",
  },
  en: {
    single: "Pick one",
    multi: "Pick every right option",
    ordering: "Put in order",
    matching: "Match the pairs",
    submit: "Check",
    again: "Try again",
    right: "Right",
    partly: "Partly right",
    wrong: "Not quite",
    up: "Up",
    down: "Down",
    choose: "Choose…",
    distinct: "Use each option on the right once.",
    failed: "Could not check; try again later.",
    why: "Explanation",
    tradeoff: "Trade-off",
    changes: "When the answer changes",
    follow: "The interviewer's follow-up",
    spoken: "How to say it in an interview (about 30 seconds)",
    pitfalls: "Common pitfalls",
    yourPick: "Your pick",
    order: "The right order",
    broken: "This step must come before",
    pairs: "The right pairs",
    earned: (xp: number, chalk: number) => `+${xp} XP · +${chalk} chalk`,
    min: "min",
  },
};

const LEVEL_CLASS = { Junior: "is-junior", Middle: "is-middle", Senior: "is-senior" };

export function Question({
  item,
  index,
  onRight,
}: {
  item: SysItem;
  index: number;
  onRight: (id: string) => void;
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

  return (
    <article
      className={`sys-q${status ? ` is-${status}` : ""}`}
      aria-labelledby={`${item.id}-title`}
    >
      <header className="sys-q-head">
        <span className="sys-q-no">{String(index + 1).padStart(2, "0")}</span>
        <span className="sys-q-kind">{t[item.kind]}</span>
        <span className={`sys-q-level ${LEVEL_CLASS[item.level]}`}>{item.level}</span>
        <span className="sys-q-min">
          {item.minutes} {t.min}
        </span>
      </header>
      <div id={`${item.id}-title`}>
        <Rich text={p(item.prompt)} className="sys-q-prompt" />
      </div>

      {(item.kind === "single" || item.kind === "multi") && item.options && (
        <ul className="sys-options">
          {item.options.map((option, i) => {
            const picked = choice.includes(i);
            const isRight = verdict?.answer.correct?.includes(i);
            return (
              // biome-ignore lint/suspicious/noArrayIndexKey: fixed text, never reordered
              <li key={i}>
                <button
                  type="button"
                  className={`sys-option${picked ? " is-picked" : ""}${done ? (isRight ? " is-answer" : picked ? " is-miss" : "") : ""}`}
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

      {!done && (
        <div className="sys-actions">
          <button type="button" className="sys-submit" disabled={!ready || busy} onClick={submit}>
            {t.submit}
          </button>
          {error && <span className="sys-note">{t.failed}</span>}
        </div>
      )}

      {verdict && (
        <Explained
          item={item}
          verdict={verdict}
          order={order}
          pairs={pairs}
          lang={lang}
          status={status ?? "wrong"}
          onAgain={reset}
        />
      )}
    </article>
  );
}

type Strings = (typeof UI)["vi"];

function Why({
  text,
  right,
  picked,
  t,
}: { text: string; right: boolean; picked: boolean; t: Strings }) {
  return (
    <div className={`sys-why${right ? " is-answer" : ""}`}>
      {picked && <span className="sys-why-pick">{t.yourPick}</span>}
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

      <section>
        <h4>{t.why}</h4>
        <Rich text={p(a.explain)} />
      </section>
      <section>
        <h4>{t.tradeoff}</h4>
        <Rich text={p(a.tradeoff)} />
      </section>
      {a.changes_when && (
        <section>
          <h4>{t.changes}</h4>
          <Rich text={p(a.changes_when)} />
        </section>
      )}
      {a.follow_up && (
        <section className="sys-follow">
          <h4>{t.follow}</h4>
          <Rich text={p(a.follow_up)} />
        </section>
      )}
      {a.spoken && (
        <details className="sys-spoken">
          <summary>{t.spoken}</summary>
          <Rich text={p(a.spoken)} />
        </details>
      )}
      {a.pitfalls && a.pitfalls.length > 0 && (
        <section>
          <h4>{t.pitfalls}</h4>
          <ul>
            {a.pitfalls.map((pitfall, i) => (
              // biome-ignore lint/suspicious/noArrayIndexKey: fixed text, never reordered
              <li key={i}>
                <Rich text={p(pitfall)} />
              </li>
            ))}
          </ul>
        </section>
      )}
      <button type="button" className="sys-again" onClick={onAgain}>
        {t.again}
      </button>
    </div>
  );
}
