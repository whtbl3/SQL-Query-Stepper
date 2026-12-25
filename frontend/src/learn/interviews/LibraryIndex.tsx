import { type ReactNode, memo, useEffect, useLayoutEffect, useRef, useState } from "react";
import { PracticeStatusIcon } from "../../content/PracticeStatusIcon";
import { PageActions } from "../PageActions";

const MAX_PAGE_SIZE = 15;

export function LibraryIndex<T>({
  lang,
  title,
  counts,
  tracksDrafts = true,
  switcher,
  headerAction,
  ...table
}: {
  lang: UiLang;
  title: string;
  toolbar: ReactNode;
  counts: Record<Status, number>;
  status: Status | null;
  onStatusChange: (status: Status | null) => void;
  tracksDrafts?: boolean;
  switcher: ReactNode;
  headerAction?: ReactNode;
  items: readonly T[];
  renderRow: (item: T) => ReactNode;
  pageOffset: number;
  onPageOffsetChange: (offset: number) => void;
}) {
  return (
    <main className="ui page practice iv-library iv-index-page" lang={lang}>
      <div className="iv-index">
        <header className="iv-library-head">
          <div className="iv-title">
            <h1>{title}</h1>
            <ProgressSummary lang={lang} counts={counts} tracksDrafts={tracksDrafts} />
          </div>
          <PageActions>{headerAction}</PageActions>
        </header>
        <div className="iv-library-tabs">{switcher}</div>
        <LibraryTable lang={lang} counts={counts} tracksDrafts={tracksDrafts} {...table} />
      </div>
    </main>
  );
}

/** The library's toolbar, table and pager, without the page around them: the Interviews pages
 *  and the System Design question lists share it (owner, 2026-12-03). Its children sit directly
 *  in the caller's container, so the Interviews page grid can fit the table to the screen. */
export function LibraryTable<T>({
  lang,
  toolbar,
  counts,
  status,
  onStatusChange,
  tracksDrafts = true,
  items,
  renderRow,
  pageOffset,
  onPageOffsetChange,
  labels,
}: {
  lang: UiLang;
  toolbar: ReactNode;
  counts: Record<Status, number>;
  status: Status | null;
  onStatusChange: (status: Status | null) => void;
  tracksDrafts?: boolean;
  items: readonly T[];
  renderRow: (item: T) => ReactNode;
  pageOffset: number;
  onPageOffsetChange: (offset: number) => void;
  /** Column heads and the count word, where the rows are not SQL or Python problems. */
  labels?: { problem: string; topics: string; difficulty: string; unit: (n: number) => string };
}) {
  const words = LIBRARY_WORDS[lang];
  const resultsRef = useRef<HTMLDivElement>(null);
  const tableRef = useRef<HTMLTableElement>(null);
  const [pageSize, setPageSize] = useState<number | null>(null);
  // Press "/" anywhere outside an input to jump straight to the library search box.
  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.key !== "/" || event.ctrlKey || event.metaKey || event.altKey) return;
      const target = event.target as HTMLElement | null;
      if (
        target &&
        (target.tagName === "INPUT" || target.tagName === "TEXTAREA" || target.isContentEditable)
      ) {
        return;
      }
      const input = document.querySelector<HTMLInputElement>(".iv-search input[type='search']");
      if (!input) return;
      event.preventDefault();
      input.focus();
      input.select();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);
  useLayoutEffect(() => {
    const results = resultsRef.current;
    if (!results) return;
    const measure = () => {
      const style = getComputedStyle(results);
      if (style.getPropertyValue("--iv-fit-page").trim() !== "1") {
        setPageSize(null);
        return;
      }
      const rowHeight = Number.parseFloat(style.getPropertyValue("--iv-row-height"));
      const headerHeight = Number.parseFloat(style.getPropertyValue("--iv-table-head-height"));
      const availableRows = Math.floor(
        (results.getBoundingClientRect().height - headerHeight) / rowHeight,
      );
      setPageSize(Math.min(MAX_PAGE_SIZE, Math.max(1, availableRows)));
    };
    measure();
    const observer = new ResizeObserver(measure);
    observer.observe(results);
    return () => observer.disconnect();
  }, []);
  const resultCount = items.length;
  const size = pageSize ?? MAX_PAGE_SIZE;
  const pageCount = Math.max(1, Math.ceil(resultCount / size));
  const currentPage = Math.min(Math.floor(pageOffset / size) + 1, pageCount);
  const start = (currentPage - 1) * size;
  const end = Math.min(start + size, resultCount);
  const countLabel = labels
    ? labels.unit(resultCount)
    : lang === "vi"
      ? "bài"
      : resultCount === 1
        ? "problem"
        : "problems";
  return (
    <>
      <div className="iv-toolbar">
        {toolbar}
        <ProgressFilters
          lang={lang}
          counts={counts}
          status={status}
          onChange={onStatusChange}
          tracksDrafts={tracksDrafts}
        />
      </div>
      <div className="iv-results" ref={resultsRef}>
        {resultCount > 0 ? (
          <table ref={tableRef} tabIndex={-1} className="iv-catalog" aria-label={words.library}>
            <thead>
              <tr>
                <th scope="col" className="iv-status-cell">
                  <span className="visually-hidden">{words.status}</span>
                </th>
                <th scope="col" className="iv-num-cell">
                  #
                </th>
                <th scope="col">{labels?.problem ?? words.problem}</th>
                <th scope="col" className="iv-topic-cell">
                  {labels?.topics ?? words.topics}
                </th>
                <th scope="col" className="iv-level-cell">
                  {labels?.difficulty ?? words.difficulty}
                </th>
              </tr>
            </thead>
            <tbody className="iv-rows" style={{ counterReset: `iv-row ${start}` }}>
              {items.slice(start, end).map(renderRow)}
            </tbody>
          </table>
        ) : (
          <p className="iv-empty">{words.empty}</p>
        )}
      </div>
      <div className="iv-pagination-footer">
        <output>
          {pageCount > 1 ? `${start + 1}–${end} / ` : ""}
          {resultCount} {countLabel}
        </output>
        {pageCount > 1 && (
          <LibraryPagination
            lang={lang}
            page={currentPage}
            pageCount={pageCount}
            onPageChange={(nextPage) => {
              onPageOffsetChange((nextPage - 1) * size);
              if (pageSize === null) {
                tableRef.current?.scrollIntoView({ block: "start" });
                tableRef.current?.focus({ preventScroll: true });
              } else if (resultsRef.current) {
                resultsRef.current.scrollTop = 0;
              }
            }}
          />
        )}
      </div>
    </>
  );
}

function LibraryPagination({
  lang,
  page,
  pageCount,
  onPageChange,
}: {
  lang: UiLang;
  page: number;
  pageCount: number;
  onPageChange: (page: number) => void;
}) {
  const words = LIBRARY_WORDS[lang];
  return (
    <nav className="iv-pagination" aria-label={words.pagination}>
      <button
        type="button"
        className="iv-page-step"
        aria-label={words.previousPage}
        disabled={page === 1}
        onClick={() => onPageChange(page - 1)}
      >
        <Chevron flip />
      </button>
      {pageItems(page, pageCount).map((item, index) =>
        item === null ? (
          // biome-ignore lint/suspicious/noArrayIndexKey: an ellipsis has no identity but its slot
          <span key={`gap-${index}`} className="iv-page-gap" aria-hidden="true">
            …
          </span>
        ) : (
          <button
            key={item}
            type="button"
            aria-label={`${words.page} ${item}`}
            aria-current={item === page ? "page" : undefined}
            onClick={() => onPageChange(item)}
          >
            {item}
          </button>
        ),
      )}
      <button
        type="button"
        className="iv-page-step"
        aria-label={words.nextPage}
        disabled={page === pageCount}
        onClick={() => onPageChange(page + 1)}
      >
        <Chevron />
      </button>
    </nav>
  );
}

/** Page buttons in seven fixed slots, so the pager never jumps in width: the first and last
 *  page always, the current one with its neighbours, and an ellipsis (null) for the rest. */
function pageItems(page: number, count: number): (number | null)[] {
  const range = (from: number, to: number) =>
    Array.from({ length: to - from + 1 }, (_, index) => from + index);
  if (count <= 7) return range(1, count);
  if (page <= 4) return [...range(1, 5), null, count];
  if (page >= count - 3) return [1, null, ...range(count - 4, count)];
  return [1, null, page - 1, page, page + 1, null, count];
}

function Chevron({ flip = false }: { flip?: boolean }) {
  return (
    <svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true" fill="none">
      <path
        d={flip ? "M10 3.5 5.5 8l4.5 4.5" : "M6 3.5 10.5 8 6 12.5"}
        stroke="currentColor"
        strokeWidth="1.6"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

type LibraryFilters = {
  query: string;
  topic: string | null;
  difficulty: string | null;
  status: Status | null;
};

export function useLibraryFilters(initialTopic?: string) {
  const [filters, setFilters] = useState<LibraryFilters>({
    query: "",
    topic: initialTopic ?? null,
    difficulty: null,
    status: null,
  });
  const [pageOffset, setPageOffset] = useState(0);

  function updateFilters(changes: Partial<LibraryFilters>) {
    setFilters((current) => ({ ...current, ...changes }));
    setPageOffset(0);
  }

  return { filters, updateFilters, pageOffset, setPageOffset };
}

type Level = "Easy" | "Medium" | "Hard";

/** Where a learner stands on one problem: never opened or left empty, a draft written but no
 *  pass yet, or passed (2026-12-02). */
export type Status = "todo" | "started" | "solved";
const STATUSES: readonly Status[] = ["solved", "started", "todo"];
const STATUS_LABEL: Record<UiLang, Record<Status, string>> = {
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

function StatusMark({ status, lang }: { status: Status; lang: UiLang }) {
  const label = STATUS_LABEL[lang][status];
  return (
    <span className="iv-state" data-status={status} title={label}>
      <span className="visually-hidden">{label}</span>
      {status === "solved" ? (
        <PracticeStatusIcon />
      ) : (
        <svg
          className="iv-state-ring"
          viewBox="0 0 16 16"
          width="16"
          height="16"
          aria-hidden="true"
        >
          <circle cx="8" cy="8" r="6.25" fill="none" stroke="currentColor" strokeWidth="1.5" />
          {status === "started" && <path d="M8 3.25a4.75 4.75 0 0 1 0 9.5z" fill="currentColor" />}
        </svg>
      )}
    </span>
  );
}

export const ProblemRow = memo(function ProblemRow({
  href,
  title,
  topic,
  ungraded,
  difficulty,
  locked,
  isNew,
  status,
  lang,
}: {
  href: string;
  title: string;
  topic: string;
  ungraded?: string;
  difficulty: string;
  locked?: boolean;
  isNew?: boolean;
  status: Status;
  lang: UiLang;
}) {
  const words = LIBRARY_WORDS[lang];
  return (
    <tr data-passed={status === "solved" || undefined} data-status={status}>
      <td className="iv-status-cell">
        <StatusMark status={status} lang={lang} />
      </td>
      <td className="iv-num-cell" aria-hidden="true" />
      <td className="iv-problem">
        <span className="iv-problem-line">
          <a className="iv-problem-title" href={href} title={title}>
            {title}
          </a>
          {locked && <span className="pm-lock">Premium</span>}
          {isNew && <span className="iv-new-problem">New</span>}
        </span>
        <div className="iv-problem-details">
          <span className="iv-topic-inline" title={topic}>
            {topic}
          </span>
          {ungraded && <span className="iv-ungraded">{ungraded}</span>}
        </div>
      </td>
      <td className="iv-topic-cell">
        <span className="iv-topic-chip">{topic}</span>
      </td>
      <td className="iv-level-cell">
        <span className={`iv-level exercise-tag level-${difficulty.toLowerCase()}`}>
          {words.levels[difficulty as Level] ?? difficulty}
        </span>
      </td>
    </tr>
  );
});

function ProgressFilters({
  counts,
  status,
  onChange,
  tracksDrafts,
  lang,
}: {
  counts: Record<Status, number>;
  status: Status | null;
  onChange: (status: Status | null) => void;
  tracksDrafts: boolean;
  lang: UiLang;
}) {
  const words = LIBRARY_WORDS[lang];
  const statuses = tracksDrafts ? STATUSES : STATUSES.filter((id) => id !== "started");
  return (
    <fieldset className="iv-status-progress">
      <legend className="visually-hidden">{words.status}</legend>
      <div className="iv-progress-buttons">
        <button type="button" aria-pressed={status === null} onClick={() => onChange(null)}>
          {words.all}
        </button>
        {statuses.map((id) => (
          <button
            key={id}
            type="button"
            data-status={id}
            aria-pressed={status === id}
            onClick={() => onChange(id)}
          >
            <span>{id === "todo" ? words.todo : STATUS_LABEL[lang][id]}</span>
            <strong>{counts[id]}</strong>
          </button>
        ))}
      </div>
    </fieldset>
  );
}

/** How far the learner is through the library: a slim bar and "4 / 233 solved", beside the
 *  title. The filter buttons live with the other filters (2026-12-03). */
function ProgressSummary({
  lang,
  counts,
  tracksDrafts,
}: {
  lang: UiLang;
  counts: Record<Status, number>;
  tracksDrafts: boolean;
}) {
  const total = counts.solved + counts.started + counts.todo;
  const statuses = tracksDrafts ? STATUSES : STATUSES.filter((id) => id !== "started");
  return (
    <p className="iv-progress-summary">
      <span className="iv-progress-track" aria-hidden="true">
        {statuses.map((id) => (
          <span key={id} data-status={id} style={{ flexGrow: counts[id] }} />
        ))}
      </span>
      <span>
        <strong>{counts.solved}</strong> / {total}
        <small>{LIBRARY_WORDS[lang].solvedOf}</small>
      </span>
    </p>
  );
}

export function countStatuses<T>(items: readonly T[], statusOf: (item: T) => Status) {
  const counts: Record<Status, number> = { todo: 0, started: 0, solved: 0 };
  for (const item of items) counts[statusOf(item)] += 1;
  return counts;
}

/** The library's own words in both content languages (2026-12-02): the chrome follows the
 *  VI / EN switch, as the titles do. The workspace stays English (a judge's words). */
export type UiLang = "vi" | "en";
export const LIBRARY_WORDS = {
  en: {
    search: "Search problems, tags or patterns…",
    difficulty: "Difficulty",
    status: "Status",
    all: "All",
    todo: "To do",
    solvedOf: "solved",
    topics: "Topics",
    problem: "Problem",
    page: "Page",
    pagination: "Change result page",
    previousPage: "Previous page",
    nextPage: "Next page",
    empty: "No matching problems. Try another search or filter.",
    library: "Problem library",
    levels: { Easy: "Easy", Medium: "Medium", Hard: "Hard" },
  },
  vi: {
    search: "Tìm bài, chủ đề hoặc kỹ thuật…",
    difficulty: "Độ khó",
    status: "Trạng thái",
    all: "Tất cả",
    todo: "Chưa giải",
    solvedOf: "đã giải",
    topics: "Chủ đề",
    problem: "Bài tập",
    page: "Trang",
    pagination: "Chuyển trang kết quả",
    previousPage: "Trang trước",
    nextPage: "Trang sau",
    empty: "Không có bài nào khớp. Thử từ khóa hoặc bộ lọc khác.",
    library: "Thư viện bài",
    levels: { Easy: "Dễ", Medium: "Vừa", Hard: "Khó" },
  },
} as const;
