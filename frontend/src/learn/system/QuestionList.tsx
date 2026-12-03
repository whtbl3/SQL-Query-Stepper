import { useState } from "react";
import type { ContentLang } from "../../content/lang";
import { type SysItem, pick } from "./content";
import { UI } from "./strings";

const LEVELS = ["Junior", "Middle", "Senior"] as const;
type Level = (typeof LEVELS)[number];

const words = (lang: ContentLang) =>
  lang === "vi"
    ? {
        level: "Cấp độ",
        status: "Trạng thái",
        scope: "Phạm vi",
        all: "Tất cả",
        todo: "Chưa đúng",
        done: "Đã đúng",
        start: "Bắt đầu luyện",
        resume: "Làm câu tiếp theo",
        none: "Không có câu nào khớp bộ lọc.",
        shown: (n: number, total: number) => (n === total ? `${n} câu` : `${n} / ${total} câu`),
        levelText: {
          Junior: "Nhận diện vấn đề và giải pháp",
          Middle: "Triển khai giải pháp và xử lý tình huống lỗi",
          Senior: "Thiết kế dưới ràng buộc, phân tích trade-off, bảo vệ quyết định",
        } as Record<Level, string>,
      }
    : {
        level: "Level",
        status: "Status",
        scope: "Scope",
        all: "All",
        todo: "Not solved",
        done: "Solved",
        start: "Start practising",
        resume: "Next unsolved",
        none: "No question matches these filters.",
        shown: (n: number, total: number) =>
          n === total ? `${n} questions` : `${n} / ${total} questions`,
        levelText: {
          Junior: "Recognise the problem and the solution",
          Middle: "Implement it and handle failure scenarios",
          Senior: "Design under constraints, weigh trade-offs, defend the decision",
        } as Record<Level, string>,
      };

/** One segmented filter: a label and its options, the chosen one pressed. */
function Segment<T extends string>({
  label,
  value,
  options,
  onChange,
}: {
  label: string;
  value: T;
  options: { id: T; label: string; count?: number }[];
  onChange: (value: T) => void;
}) {
  return (
    <fieldset className="sx-seg">
      <legend>{label}</legend>
      {options.map((o) => (
        <button
          key={o.id}
          type="button"
          aria-pressed={o.id === value}
          onClick={() => onChange(o.id)}
        >
          {o.label}
          {o.count !== undefined && <span>{o.count}</span>}
        </button>
      ))}
    </fieldset>
  );
}

/** A question catalog as a list (2026-12-03, Linear-style): filter by level, status and, in a
 *  group, by pattern; rows grouped by level, each with its status, title and quiet metadata.
 *  A row opens the question in the workspace at its own address, so it can be revisited. */
export function QuestionList({
  questions,
  solved,
  lang,
  hrefOf,
  scopes,
  initialScope = "all",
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
  const [level, setLevel] = useState<"all" | Level>("all");
  const [status, setStatus] = useState<"all" | "todo" | "done">("all");
  const [scope, setScope] = useState(initialScope);
  const scopeOf = (item: SysItem) => scopes?.find((s) => s.has(item));

  const inScope = questions.filter((q) => scope === "all" || scopeOf(q)?.id === scope);
  const shown = inScope.filter(
    (q) =>
      (level === "all" || q.level === level) &&
      (status === "all" || (status === "done") === solved.includes(q.id)),
  );
  const next = shown.find((q) => !solved.includes(q.id)) ?? shown[0];

  return (
    <section className="sx-list">
      <div className="sx-list-bar">
        <Segment
          label={w.level}
          value={level}
          onChange={setLevel}
          options={[
            { id: "all", label: w.all },
            ...LEVELS.map((l) => ({
              id: l,
              label: l,
              count: inScope.filter((q) => q.level === l).length,
            })),
          ]}
        />
        <Segment
          label={w.status}
          value={status}
          onChange={setStatus}
          options={[
            { id: "all", label: w.all },
            { id: "todo", label: w.todo },
            { id: "done", label: w.done },
          ]}
        />
        {scopes && (
          <label className="sx-scope">
            <span>{w.scope}</span>
            <select value={scope} onChange={(e) => setScope(e.target.value)}>
              <option value="all">{w.all}</option>
              {scopes.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.label}
                </option>
              ))}
            </select>
          </label>
        )}
        <span className="sx-list-count">{w.shown(shown.length, questions.length)}</span>
        {next && (
          <a className="sx-list-start" href={hrefOf(next.id)}>
            {solved.some((id) => inScope.some((q) => q.id === id)) ? w.resume : w.start}{" "}
            <span className="sx-glyph" aria-hidden="true">
              →
            </span>
          </a>
        )}
      </div>

      {shown.length === 0 && <p className="sx-list-empty">{w.none}</p>}
      {LEVELS.map((l) => {
        const rows = shown.filter((q) => q.level === l);
        if (rows.length === 0) return null;
        return (
          <div key={l} className="sx-list-group">
            <h3>
              <span className={`sx-level is-${l.toLowerCase()}`}>{l}</span>
              <span>{w.levelText[l]}</span>
              <small>{rows.length}</small>
            </h3>
            <ul>
              {rows.map((q) => {
                const done = solved.includes(q.id);
                return (
                  <li key={q.id}>
                    <a href={hrefOf(q.id)} className={done ? "is-done" : undefined}>
                      <span className="sx-status" role="img" aria-label={done ? w.done : w.todo} />
                      <span className="sx-list-title">{pick(q.title, lang)}</span>
                      {scopes && <span className="sx-list-scope">{scopeOf(q)?.label}</span>}
                      <span className="sx-list-kind">{q.kind === "case" ? t.case : t[q.kind]}</span>
                      <span className="sx-list-min">
                        {q.minutes} {t.min}
                      </span>
                    </a>
                  </li>
                );
              })}
            </ul>
          </div>
        );
      })}
    </section>
  );
}
