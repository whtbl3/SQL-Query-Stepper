import { type ReactNode, useState } from "react";
import { PracticeStatusIcon } from "../../content/PracticeStatusIcon";

/** The interview libraries' page (2026-12-02, option B): no hero. The title, one sentence and
 *  the tags down the left; the search, the filters and the solved count above the problems on
 *  the right, so the list is the page and its first rows are on the first screen. */
export function LibraryIndex({
  lang,
  title,
  intro,
  tags,
  toolbar,
  summary,
  label,
  children,
}: {
  lang: string;
  title: string;
  intro: string;
  /** The tag filter (a nav of buttons). */
  tags: ReactNode;
  /** The search, the level filter and the SQL / Python switch. */
  toolbar: ReactNode;
  summary: ReactNode;
  label: string;
  children: ReactNode;
}) {
  return (
    <main className="ui page practice iv-library iv-index-page" lang={lang}>
      <div className="iv-index">
        <aside className="iv-side">
          <h1 id="practice-title">{title}</h1>
          <p className="iv-side-intro">{intro}</p>
          {tags}
        </aside>
        <div className="iv-index-main">
          <div className="iv-toolbar">{toolbar}</div>
          {summary}
          <section className="iv-catalog" aria-label={label}>
            {children}
          </section>
        </div>
      </div>
    </main>
  );
}

type Level = "Easy" | "Medium" | "Hard";

/** Where a learner stands on one problem: never opened or left empty, a draft written but no
 *  pass yet, or passed (2026-12-02). */
export type Status = "todo" | "started" | "solved";
export const STATUSES: readonly Status[] = ["todo", "started", "solved"];
export const STATUS_LABEL: Record<UiLang, Record<Status, string>> = {
  en: { todo: "Not started", started: "In progress", solved: "Solved" },
  vi: { todo: "Chưa giải", started: "Đang giải", solved: "Đã giải" },
};

/** A SQL problem is started when any engine's draft for it holds text (the editor saves a
 *  draft on the first keystroke). */
export function startedSql(id: string): boolean {
  try {
    return ["sql", "pandas", "pyspark"].some(
      (engine) =>
        (localStorage.getItem(`chalkline.interviews.${engine}.${id}`) ?? "").trim() !== "",
    );
  } catch {
    return false;
  }
}

/** The mark at the start of a row: a check, a half-filled ring, or an empty ring; its name is
 *  the status. */
export function StatusMark({ status, lang }: { status: Status; lang: UiLang }) {
  const label = STATUS_LABEL[lang][status];
  return (
    <span className="iv-state" data-status={status} title={label}>
      <span className="visually-hidden">{label}</span>
      {status === "solved" ? (
        <PracticeStatusIcon />
      ) : (
        <span className={status === "started" ? "iv-open iv-half" : "iv-open"} aria-hidden="true" />
      )}
    </span>
  );
}

/** How many are solved and in progress, as figures and a bar, beside how many of each level
 *  the library has. */
export function SolvedSummary({
  counts,
  total,
  levels,
  lang,
}: {
  counts: Record<Status, number>;
  total: number;
  levels: Record<Level, number>;
  lang: UiLang;
}) {
  const vi = lang === "vi";
  const solved = total > 0 ? counts.solved / total : 0;
  const started = total > 0 ? counts.started / total : 0;
  return (
    <div className="iv-solved">
      <p className="iv-solved-count">
        <strong>{counts.solved}</strong> {vi ? `/ ${total} đã giải` : `of ${total} solved`}
      </p>
      <p className="iv-solved-started">
        <strong>{counts.started}</strong> {vi ? "đang giải" : "in progress"}
      </p>
      <span className="iv-solved-bar" aria-hidden="true">
        <span className="started" style={{ transform: `scaleX(${solved + started})` }} />
        <span className="solved" style={{ transform: `scaleX(${solved})` }} />
      </span>
      <ul className="iv-solved-levels" aria-label={vi ? "Số bài theo độ khó" : "Problems by level"}>
        {(["Easy", "Medium", "Hard"] as const).map((level) => (
          <li key={level} className={`exercise-tag level-${level.toLowerCase()}`}>
            {LIBRARY_WORDS[lang].levels[level]} {levels[level]}
          </li>
        ))}
      </ul>
    </div>
  );
}

export function countStatuses<T>(items: readonly T[], statusOf: (item: T) => Status) {
  const counts: Record<Status, number> = { todo: 0, started: 0, solved: 0 };
  for (const item of items) counts[statusOf(item)] += 1;
  return counts;
}

export function countLevels(items: readonly { difficulty: string }[]): Record<Level, number> {
  const counts: Record<Level, number> = { Easy: 0, Medium: 0, Hard: 0 };
  for (const item of items) {
    if (item.difficulty in counts) counts[item.difficulty as Level] += 1;
  }
  return counts;
}

/** The library's own words in both content languages (2026-12-02): the chrome follows the
 *  VI / EN switch, as the titles do. The workspace stays English (a judge's words). */
export type UiLang = "vi" | "en";
export const LIBRARY_WORDS = {
  en: {
    search: "Search problems, tags or patterns…",
    difficulty: "Difficulty",
    allLevels: "All levels",
    status: "Status",
    allStatuses: "All statuses",
    all: "All",
    problems: "problems",
    done: "done",
    minutes: "min",
    empty: "No matching problems. Try another search or filter.",
    library: "Problem library",
    levels: { Easy: "Easy", Medium: "Medium", Hard: "Hard" },
    collapse: "Collapse",
    expand: "Expand",
  },
  vi: {
    search: "Tìm bài, chủ đề hoặc kỹ thuật…",
    difficulty: "Độ khó",
    allLevels: "Mọi độ khó",
    status: "Trạng thái",
    allStatuses: "Mọi trạng thái",
    all: "Tất cả",
    problems: "bài",
    done: "đã giải",
    minutes: "phút",
    empty: "Không có bài nào khớp. Thử từ khóa hoặc bộ lọc khác.",
    library: "Thư viện bài",
    levels: { Easy: "Dễ", Medium: "Vừa", Hard: "Khó" },
    collapse: "Thu gọn",
    expand: "Mở ra",
  },
} as const;

/** Which topics are folded shut; all are open at first. */
export function useFolded(): [(tag: string) => boolean, (tag: string) => void] {
  const [folded, setFolded] = useState<ReadonlySet<string>>(new Set());
  const toggle = (tag: string) =>
    setFolded((before) => {
      const next = new Set(before);
      if (!next.delete(tag)) next.add(tag);
      return next;
    });
  return [(tag) => folded.has(tag), toggle];
}

/** One topic of the list: its head stays at the top of the list while its rows scroll under
 *  it, and a click on its name folds the rows away or brings them back (2026-12-02). */
export function TopicGroup({
  id,
  title,
  meta,
  open,
  onToggle,
  children,
}: {
  id: string;
  title: string;
  meta: ReactNode;
  open: boolean;
  onToggle: () => void;
  children: ReactNode;
}) {
  return (
    <section className="iv-group" aria-labelledby={id} data-open={open}>
      <header className="iv-group-head">
        <h2 id={id}>
          <button type="button" aria-expanded={open} onClick={onToggle}>
            <Chevron />
            {title}
          </button>
        </h2>
        {meta}
      </header>
      {open && children}
    </section>
  );
}

function Chevron() {
  return (
    <svg
      className="iv-fold"
      viewBox="0 0 16 16"
      width="14"
      height="14"
      aria-hidden="true"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d="M4 6l4 4 4-4" />
    </svg>
  );
}
