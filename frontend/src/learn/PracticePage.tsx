import { type FormEvent, useEffect, useRef, useState } from "react";
import { ChalkPlot } from "./Brand";
import { FilterSelect } from "./FilterSelect";
import data from "./practice-data.json";
import { installReveal } from "./reveal";
import "./practice.css";

export type PracticeArea = "modeling" | "interviews";

interface Exercise {
  title: string;
  level: string;
  topic: string;
  tags: string[];
  summary: string;
  points: string[];
}

const LEVELS = ["Easy", "Medium", "Hard"];
const LEVEL_NAMES: Record<string, string> = { Easy: "Dễ", Medium: "Vừa", Hard: "Khó" };
const levelName = (level: string) => LEVEL_NAMES[level] ?? level;

/** What each of the two Practice pages says about itself; the exercises are in
 *  practice-data.json. */
const AREAS = {
  modeling: {
    eyebrow: "LUYỆN TẬP / THIẾT KẾ DỮ LIỆU",
    title: "Thiết kế dữ liệu.",
    accent: "Đúng từ grain.",
    lead: "Luyện xác định grain, quan hệ, khóa và lịch sử thay đổi. Thực hành mô hình trước khi triển khai.",
    process: [
      "Xác định grain và thực thể",
      "Thiết kế bảng và quan hệ",
      "Kiểm tra ràng buộc dữ liệu",
    ],
    label: "BÀI TẬP SCHEMA",
    heading: "Thư viện bài tập",
    unit: "bài tập",
    topicName: "chủ đề",
    search: "Tìm bài hoặc chủ đề",
    empty: "Không tìm thấy bài phù hợp.",
    open: "Mở bài",
    index: () => "SCHEMA",
    dialog: "THIẾT KẾ DỮ LIỆU / BÀI THIẾT KẾ",
  },
  interviews: {
    eyebrow: "LUYỆN TẬP / PHỎNG VẤN",
    title: "Nghĩ cho rõ.",
    accent: "Giải thích quyết định.",
    lead: "Thực hành các tình huống Coding, System Design, Debugging và Data Modeling. Đọc đề, giải quyết và tự kiểm tra theo tiêu chí.",
    process: ["Làm rõ yêu cầu", "Trình bày hướng giải", "Tự kiểm tra theo tiêu chí"],
    label: "LUYỆN PHỎNG VẤN",
    heading: "Thư viện tình huống",
    unit: "tình huống",
    topicName: "dạng bài",
    search: "Tìm tình huống",
    empty: "Không tìm thấy tình huống phù hợp.",
    open: "Bắt đầu",
    index: (e: Exercise) => e.topic.toUpperCase(),
    dialog: "PHỎNG VẤN / TỰ LUYỆN",
  },
} as const;

/** The line behind a Practice hero, in cells of its 68px ruling from the lower left. */
const HERO_LINE = [
  [-1, 1],
  [5, 1],
  [9, 0],
  [14, 2],
  [19, 1],
  [25, 3],
  [40, 3],
] as const;

const two = (n: number) => String(n).padStart(2, "0");

/** A card's tags: a modeling exercise leads with its topic, then two of its own that do not
 *  repeat it; an interview case shows all of its tags. */
function tagsOf(e: Exercise, area: PracticeArea): string[] {
  if (area === "interviews") return e.tags;
  const others = e.tags.filter((tag) => tag.toLowerCase() !== e.topic.toLowerCase());
  return [e.topic, ...others.slice(0, 2)];
}

/** A Practice page (Data Modeling or Interviews): what the area trains, then its exercises
 *  with a topic and a level filter and a search. A card opens its exercise in a dialog. */
export function PracticePage({ area }: { area: PracticeArea }) {
  const about = AREAS[area];
  const exercises: Exercise[] = data[area];
  const topics = [...new Set(exercises.map((e) => e.topic))];
  const [chosenTopics, setTopics] = useState<string[]>([]);
  const [level, setLevel] = useState<string | null>(null);
  const [query, setQuery] = useState("");
  const [opened, setOpened] = useState<number | null>(null);
  const page = useRef<HTMLElement>(null);
  useEffect(() => (page.current ? installReveal(page.current) : undefined), []);

  const needle = query.trim().toLowerCase();
  const shown = exercises
    .map((exercise, i) => ({ exercise, i }))
    .filter(
      ({ exercise: e }) =>
        (chosenTopics.length === 0 || chosenTopics.includes(e.topic)) &&
        (level === null || e.level === level) &&
        [e.title, e.topic, e.summary, ...e.tags].join(" ").toLowerCase().includes(needle),
    );
  const current = opened === null ? null : exercises[opened];

  return (
    <main className="ui page practice" ref={page}>
      <section className="practice-hero" aria-labelledby="practice-title">
        <ChalkPlot points={HERO_LINE} cell={68} lit={3} />
        <div>
          <p className="home-eyebrow">{about.eyebrow}</p>
          <h1 id="practice-title">
            {about.title}
            <span>{about.accent}</span>
          </h1>
          <p className="lead">{about.lead}</p>
        </div>
        <ol className="practice-process">
          {about.process.map((line, i) => (
            <li key={line}>
              <span>{two(i + 1)}</span>
              {line}
            </li>
          ))}
        </ol>
      </section>

      <section className="practice-catalog" aria-labelledby="practice-list-title" data-reveal>
        <p className="home-section-label">{about.label}</p>
        <div className="practice-head">
          <h2 id="practice-list-title">{about.heading}</h2>
          <p className="practice-count" aria-live="polite">
            {shown.length} {about.unit}
          </p>
        </div>
        <div className="practice-filters">
          <FilterSelect
            multiple
            label={about.topicName === "dạng bài" ? "Dạng bài" : "Chủ đề"}
            options={topics.map((id) => ({ id, label: id }))}
            allLabel={about.topicName === "dạng bài" ? "Tất cả dạng bài" : "Tất cả chủ đề"}
            countWord={about.topicName}
            hint="Có thể chọn nhiều mục"
            value={chosenTopics}
            onChange={setTopics}
          />
          <FilterSelect
            label="Độ khó"
            options={LEVELS.map((id) => ({ id, label: levelName(id) }))}
            allLabel="Tất cả độ khó"
            countWord="mức"
            value={level}
            onChange={setLevel}
          />
          <label className="practice-search">
            <span className="visually-hidden">{about.search}</span>
            <input
              type="search"
              value={query}
              placeholder={`${about.search}…`}
              onChange={(e) => setQuery(e.target.value)}
            />
          </label>
        </div>
        {shown.length === 0 ? (
          <p className="practice-empty">{about.empty}</p>
        ) : (
          <ul className={`practice-grid ${area}`}>
            {shown.map(({ exercise: e, i }) => (
              <li key={e.title}>
                <button type="button" className="practice-card" onClick={() => setOpened(i)}>
                  <span className="practice-card-top">
                    <span className="practice-index">
                      {about.index(e)} / {two(i + 1)}
                    </span>
                    <span className={`practice-level ${e.level.toLowerCase()}`}>
                      {levelName(e.level)}
                    </span>
                  </span>
                  <strong>{e.title}</strong>
                  <span className="practice-summary">{e.summary}</span>
                  <span className="practice-tags">
                    {tagsOf(e, area).map((tag) => (
                      <span key={tag}>{tag}</span>
                    ))}
                  </span>
                  <span className="practice-open">
                    {about.open} <span aria-hidden="true">↗</span>
                  </span>
                </button>
              </li>
            ))}
          </ul>
        )}
        <p className="practice-note">
          Các tiêu chí trong bài dùng để tự đánh giá; chưa có chấm điểm tự động.
        </p>
      </section>

      <footer className="datacravio-footer">
        <span>Chalkline.</span>
        <p>Luôn tò mò. Xây dựng cùng dữ liệu.</p>
        <a href="/sandbox">Mở Sandbox ↗</a>
      </footer>

      <ExerciseDialog
        kind={about.dialog}
        exercise={current}
        onClose={() => setOpened(null)}
        key={opened ?? "none"}
      >
        {current && area === "modeling" && <SchemaPad />}
        {current && area === "interviews" && opened !== null && (
          <InterviewPad exercise={current} index={opened} />
        )}
      </ExerciseDialog>
    </main>
  );
}

/** The exercise over the page: a native modal dialog (focus trapped, Esc closes), also
 *  closed by a click on the backdrop. */
function ExerciseDialog({
  kind,
  exercise,
  onClose,
  children,
}: {
  kind: string;
  exercise: Exercise | null;
  onClose: () => void;
  children: React.ReactNode;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const dialog = ref.current;
    if (!dialog) return;
    if (exercise && !dialog.open) dialog.showModal();
    if (!exercise && dialog.open) dialog.close();
  }, [exercise]);
  return (
    <dialog
      ref={ref}
      className="practice-dialog"
      aria-labelledby="practice-dialog-title"
      onClose={onClose}
      onClick={(e) => {
        if (e.target === ref.current) onClose();
      }}
      onKeyDown={(e) => {
        if (e.key === "Escape") onClose();
      }}
    >
      {exercise && (
        <>
          <header>
            <span>{kind}</span>
            <button type="button" aria-label="Đóng" onClick={onClose}>
              ✕
            </button>
          </header>
          <div className="practice-dialog-body">
            <h2 id="practice-dialog-title">{exercise.title}</h2>
            <p className="lead">{exercise.summary}</p>
            <h3>Cần làm rõ</h3>
            <ul className="practice-points">
              {exercise.points.map((point) => (
                <li key={point}>{point}</li>
              ))}
            </ul>
            {children}
          </div>
        </>
      )}
    </dialog>
  );
}

interface Table {
  name: string;
  fields: [string, string][];
}

const NAME = /^[A-Za-z_][A-Za-z0-9_]*$/;
const TYPES = ["STRING", "BIGINT", "DATE", "DECIMAL", "BOOLEAN"];
const START: Table[] = [
  {
    name: "fact_orders",
    fields: [
      ["order_id", "BIGINT"],
      ["customer_id", "BIGINT"],
      ["order_date", "DATE"],
    ],
  },
  {
    name: "dim_customer",
    fields: [
      ["customer_id", "BIGINT"],
      ["customer_name", "STRING"],
    ],
  },
];

/** A place to sketch a schema: tables and their columns, kept for this visit only. Its check
 *  looks at names alone (a fact_ table, a dim_ table, an _id key); it does not grade. */
function SchemaPad() {
  const [tables, setTables] = useState<Table[]>(START);
  const [tableName, setTableName] = useState("");
  const [into, setInto] = useState(START[0].name);
  const [column, setColumn] = useState("");
  const [type, setType] = useState(TYPES[0]);
  const [message, setMessage] = useState(
    "Thêm bảng và cột để phác thảo schema. Chưa có kiểm định theo từng bài.",
  );

  function addTable(event: FormEvent) {
    event.preventDefault();
    const name = tableName.trim();
    if (!NAME.test(name)) {
      setMessage("Tên bảng chỉ gồm chữ, số, dấu gạch dưới; bắt đầu bằng chữ hoặc _.");
    } else if (tables.some((t) => t.name === name)) {
      setMessage("Tên bảng đã tồn tại.");
    } else {
      setTables([...tables, { name, fields: [] }]);
      setInto(name);
      setTableName("");
      setMessage(`Đã thêm bảng ${name}.`);
    }
  }

  function addColumn(event: FormEvent) {
    event.preventDefault();
    const name = column.trim();
    const target = tables.find((t) => t.name === into);
    if (!target || !NAME.test(name)) {
      setMessage("Chọn bảng và nhập tên cột hợp lệ.");
    } else if (target.fields.some(([field]) => field === name)) {
      setMessage("Cột đã tồn tại trong bảng này.");
    } else {
      setTables(
        tables.map((t) => (t === target ? { ...t, fields: [...t.fields, [name, type]] } : t)),
      );
      setColumn("");
      setMessage(`Đã thêm ${into}.${name}.`);
    }
  }

  function check() {
    const mark = (ok: boolean) => (ok ? "✓" : "–");
    const fact = tables.some((t) => t.name.startsWith("fact_"));
    const dim = tables.some((t) => t.name.startsWith("dim_"));
    const keys = tables.some((t) => t.fields.some(([field]) => field.endsWith("_id")));
    setMessage(
      `${mark(fact)} có bảng fact_ · ${mark(dim)} có bảng dim_ · ${mark(keys)} có cột khóa _id. Đây chỉ là kiểm tra tên và cấu trúc, không chấm đúng sai của bài.`,
    );
  }

  return (
    <section className="schema-pad" aria-labelledby="schema-pad-title">
      <h3 id="schema-pad-title">Bảng nháp schema</h3>
      <div className="schema-tables">
        {tables.map((table) => (
          <table key={table.name}>
            <caption>{table.name}</caption>
            <tbody>
              {table.fields.length === 0 && (
                <tr>
                  <td colSpan={2}>Chưa có cột</td>
                </tr>
              )}
              {table.fields.map(([field, kind]) => (
                <tr key={field}>
                  <th scope="row">{field}</th>
                  <td>{kind}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ))}
      </div>
      <form onSubmit={addTable}>
        <input
          aria-label="Tên bảng mới"
          placeholder="Tên bảng mới"
          maxLength={40}
          value={tableName}
          onChange={(e) => setTableName(e.target.value)}
        />
        <button type="submit">+ Bảng</button>
      </form>
      <form onSubmit={addColumn}>
        <select aria-label="Chọn bảng" value={into} onChange={(e) => setInto(e.target.value)}>
          {tables.map((table) => (
            <option key={table.name}>{table.name}</option>
          ))}
        </select>
        <input
          aria-label="Tên cột"
          placeholder="Tên cột"
          maxLength={40}
          value={column}
          onChange={(e) => setColumn(e.target.value)}
        />
        <select aria-label="Kiểu dữ liệu" value={type} onChange={(e) => setType(e.target.value)}>
          {TYPES.map((name) => (
            <option key={name}>{name}</option>
          ))}
        </select>
        <button type="submit">+ Cột</button>
      </form>
      <output className="schema-message">{message}</output>
      <button type="button" className="btn btn-primary" onClick={check}>
        Kiểm tra cấu trúc
      </button>
    </section>
  );
}

const notesKey = (index: number) => `chalkline_notes_${index}`;

/** Notes written before the rename were kept under the earlier names. */
function readNotes(index: number): string {
  try {
    return (
      localStorage.getItem(notesKey(index)) ??
      localStorage.getItem(`datacravio_notes_${index}`) ??
      localStorage.getItem(`stepwise_notes_${index}`) ??
      ""
    );
  } catch {
    return "";
  }
}

/** An interview case's workspace: the reader's own answer, kept in this browser when
 *  saved, and the case's criteria to tick off for themselves. */
function InterviewPad({ exercise, index }: { exercise: Exercise; index: number }) {
  const [notes, setNotes] = useState(() => readNotes(index));
  const [ticked, setTicked] = useState<Set<string>>(new Set());
  const [saved, setSaved] = useState<"" | "yes" | "failed">("");

  function save() {
    try {
      localStorage.setItem(notesKey(index), notes);
      setSaved("yes");
    } catch {
      setSaved("failed");
    }
  }

  return (
    <section className="interview-pad">
      <label>
        <span>Hướng giải quyết của bạn</span>
        <textarea
          value={notes}
          placeholder="Viết cách tiếp cận, giả định, thiết kế hoặc truy vấn SQL…"
          onChange={(e) => {
            setNotes(e.target.value);
            setSaved("");
          }}
        />
      </label>
      <fieldset>
        <legend>Tự kiểm tra theo tiêu chí</legend>
        {exercise.points.map((point) => (
          <label key={point}>
            <input
              type="checkbox"
              checked={ticked.has(point)}
              onChange={() => {
                const next = new Set(ticked);
                if (!next.delete(point)) next.add(point);
                setTicked(next);
              }}
            />
            {point}
          </label>
        ))}
        <p className="interview-progress" aria-live="polite">
          {ticked.size} / {exercise.points.length} tiêu chí đã đánh dấu
        </p>
      </fieldset>
      <div className="interview-actions">
        <button type="button" className="btn btn-primary" onClick={save}>
          Lưu ghi chú trên trình duyệt
        </button>
        <output>
          {saved === "yes" && "Đã lưu trong trình duyệt này."}
          {saved === "failed" && "Trình duyệt không cho lưu."}
        </output>
      </div>
    </section>
  );
}
