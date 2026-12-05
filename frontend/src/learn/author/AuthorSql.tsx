import { useEffect, useMemo, useState } from "react";
import "./AuthorSql.css";

/** Authoring a SQL interview problem (spec 068). The server checks every draft and writes
 *  nothing; saving writes two repository files, and only on the local machine. */

type Lang = "vi" | "en";
const LANGS: Lang[] = ["vi", "en"];
const DRAFT_KEY = "chalkline.author.sql.draft";
const DIFFICULTIES = ["Easy", "Medium", "Hard"];

interface TableInfo {
  name: string;
  columns: [string, string][];
  rows: number;
}

interface Draft {
  id: string;
  title: Record<Lang, string>;
  prompt: Record<Lang, string>;
  difficulty: string;
  minutes: string;
  topic: string;
  tables: string[];
  ordered: boolean;
  starter: string;
  solution: string;
  goal: Record<Lang, string>;
  rules: Record<Lang, string>;
  /** One column per line: `column | what it holds`. */
  returns: Record<Lang, string>;
  hints: Record<Lang, string>;
}

interface CheckResult {
  columns: string[];
  rows: unknown[][];
  row_count: number;
}

const EMPTY: Draft = {
  id: "",
  title: { vi: "", en: "" },
  prompt: { vi: "", en: "" },
  difficulty: "Easy",
  minutes: "10",
  topic: "",
  tables: [],
  ordered: false,
  starter: "",
  solution: "",
  goal: { vi: "", en: "" },
  rules: { vi: "", en: "" },
  returns: { vi: "", en: "" },
  hints: { vi: "", en: "" },
};

const lines = (text: string) =>
  text
    .split("\n")
    .map((line) => line.trim())
    .filter(Boolean);

/** The body the server expects: the form's text, split into the brief's parts. */
function draftBody(draft: Draft) {
  const brief = (lang: Lang) => ({
    goal: lines(draft.goal[lang]),
    rules: lines(draft.rules[lang]),
    returns: lines(draft.returns[lang]).map((row) => row.split("|").map((part) => part.trim())),
  });
  const hints = { vi: lines(draft.hints.vi), en: lines(draft.hints.en) };
  const hasHints = hints.vi.length + hints.en.length > 0;
  return {
    id: draft.id.trim(),
    title: { vi: draft.title.vi.trim(), en: draft.title.en.trim() },
    prompt: { vi: draft.prompt.vi.trim(), en: draft.prompt.en.trim() },
    brief: { vi: brief("vi"), en: brief("en") },
    difficulty: draft.difficulty,
    minutes: Number(draft.minutes),
    topic: draft.topic.trim(),
    tables: draft.tables,
    ordered: draft.ordered,
    solution: draft.solution.trim(),
    ...(draft.starter.trim() ? { starter: draft.starter.trim() } : {}),
    ...(hasHints ? { hints } : {}),
  };
}

async function call(method: string, path: string, body?: unknown) {
  const response = await fetch(path, {
    method,
    headers: body === undefined ? undefined : { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const data = await response.json().catch(() => ({}));
  return { ok: response.ok, status: response.status, data };
}

/** The reasons a request was refused: FastAPI's `detail.problems`, or the message. */
function reasons(data: { detail?: unknown }): string[] {
  const detail = data.detail;
  if (detail && typeof detail === "object" && "problems" in detail) {
    return (detail as { problems: string[] }).problems;
  }
  return [typeof detail === "string" ? detail : "The request failed"];
}

/** The draft a problem file becomes (parse endpoint) as the form's text fields. */
interface ParsedDraft {
  id?: string;
  title?: Partial<Record<Lang, string>>;
  prompt?: Partial<Record<Lang, string>>;
  difficulty?: string;
  minutes?: number;
  topic?: string;
  tables?: string[];
  ordered?: boolean;
  starter?: string;
  solution?: string;
  brief?: Partial<
    Record<Lang, { goal?: string[]; rules?: string[]; returns?: [string, string][] }>
  >;
  hints?: Partial<Record<Lang, string[]>>;
}

function fromParsed(parsed: ParsedDraft): Draft {
  const pair = (value?: Partial<Record<Lang, string>>) => ({
    vi: value?.vi ?? "",
    en: value?.en ?? "",
  });
  const brief = (lang: Lang) => parsed.brief?.[lang] ?? {};
  return {
    id: parsed.id ?? "",
    title: pair(parsed.title),
    prompt: pair(parsed.prompt),
    difficulty: parsed.difficulty ?? "Easy",
    minutes: String(parsed.minutes ?? 10),
    topic: parsed.topic ?? "",
    tables: parsed.tables ?? [],
    ordered: Boolean(parsed.ordered),
    starter: parsed.starter ?? "",
    solution: parsed.solution ?? "",
    goal: { vi: (brief("vi").goal ?? []).join("\n"), en: (brief("en").goal ?? []).join("\n") },
    rules: { vi: (brief("vi").rules ?? []).join("\n"), en: (brief("en").rules ?? []).join("\n") },
    returns: {
      vi: (brief("vi").returns ?? []).map(([c, d]) => `${c} | ${d}`).join("\n"),
      en: (brief("en").returns ?? []).map(([c, d]) => `${c} | ${d}`).join("\n"),
    },
    hints: {
      vi: (parsed.hints?.vi ?? []).join("\n"),
      en: (parsed.hints?.en ?? []).join("\n"),
    },
  };
}

function loadDraft(): Draft {
  try {
    const saved = window.localStorage.getItem(DRAFT_KEY);
    return saved ? { ...EMPTY, ...JSON.parse(saved) } : EMPTY;
  } catch {
    return EMPTY;
  }
}

export function AuthorSql() {
  const [draft, setDraft] = useState<Draft>(loadDraft);
  const [tables, setTables] = useState<TableInfo[] | null>(null);
  const [denied, setDenied] = useState(false);
  const [problems, setProblems] = useState<string[]>([]);
  const [result, setResult] = useState<CheckResult | null>(null);
  // The body that last passed the check: saving needs the same body, checked again on the server.
  const [checked, setChecked] = useState<string | null>(null);
  const [saved, setSaved] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    call("GET", "/api/authoring/sql/tables").then(({ ok, status, data }) => {
      if (ok) setTables(data.tables);
      else if (status === 403) setDenied(true);
      else setProblems(reasons(data));
    });
  }, []);

  useEffect(() => {
    window.localStorage.setItem(DRAFT_KEY, JSON.stringify(draft));
  }, [draft]);

  const body = useMemo(() => draftBody(draft), [draft]);
  const bodyKey = JSON.stringify(body);
  const passed = result !== null && checked === bodyKey;

  const set = <K extends keyof Draft>(key: K, value: Draft[K]) => {
    setDraft((current) => ({ ...current, [key]: value }));
    setResult(null);
    setChecked(null);
    setSaved(null);
  };
  const setPair = (
    key: "title" | "prompt" | "goal" | "rules" | "returns" | "hints",
    lang: Lang,
    value: string,
  ) => set(key, { ...draft[key], [lang]: value } as Draft[typeof key]);

  const toggleTable = (name: string) =>
    set(
      "tables",
      draft.tables.includes(name)
        ? draft.tables.filter((t) => t !== name)
        : [...draft.tables, name],
    );

  async function readFile(file: File) {
    const { ok, data } = await call("POST", "/api/authoring/sql/parse", {
      yaml: await file.text(),
    });
    if (!ok) {
      setProblems(reasons(data));
      return;
    }
    setProblems([]);
    setSaved(null);
    setResult(null);
    setChecked(null);
    setDraft(fromParsed(data.draft));
  }

  async function check() {
    setBusy(true);
    setSaved(null);
    const { ok, data } = await call("POST", "/api/authoring/sql/check", { draft: body });
    setBusy(false);
    if (ok) {
      setProblems([]);
      setResult(data);
      setChecked(bodyKey);
    } else {
      setResult(null);
      setChecked(null);
      setProblems(reasons(data));
    }
  }

  async function save() {
    setBusy(true);
    const { ok, data } = await call("POST", "/api/authoring/sql/save", { draft: body });
    setBusy(false);
    if (ok) {
      setProblems([]);
      const brief = data.brief_check_ok ? "" : `\n\nKiểm tra brief:\n${data.brief_check}`;
      const init = data.interviews_init_ok
        ? "Đã tính đáp án (interviews-init)."
        : `interviews-init lỗi, chạy lại bằng tay:\n${data.interviews_init}`;
      setSaved(`Đã lưu ${data.saved} vào ${data.file}. ${init}${brief}`);
      setDraft(EMPTY);
      setResult(null);
      setChecked(null);
    } else {
      setProblems(reasons(data));
    }
  }

  if (denied) {
    return (
      <main className="author-sql">
        <h1>Tạo đề SQL</h1>
        <p>Trang này chỉ dành cho tác giả.</p>
      </main>
    );
  }

  return (
    <main className="author-sql">
      <header>
        <h1>Tạo đề SQL</h1>
        <p className="author-hint">
          Nháp lưu trên trình duyệt này. Kiểm tra chạy lời giải mẫu trên dữ liệu mẫu. Lưu (chỉ trên
          máy local) ghi file YAML, hai file JSON, rồi tự tính đáp án.
        </p>
      </header>

      <section
        className="author-drop"
        onDragOver={(event) => event.preventDefault()}
        onDrop={(event) => {
          event.preventDefault();
          const file = event.dataTransfer.files[0];
          if (file) void readFile(file);
        }}
      >
        <h2>Đọc từ file YAML</h2>
        <p className="author-hint">
          Kéo file <code>&lt;id&gt;.yaml</code> vào đây, hoặc chọn file. Form sẽ được điền; rồi bấm
          Kiểm tra và Lưu. Mẫu: <code>datasets/interview_cases/authoring/sql/TEMPLATE.yaml</code>.
        </p>
        <input
          type="file"
          accept=".yaml,.yml"
          onChange={(event) => {
            const file = event.target.files?.[0];
            if (file) void readFile(file);
            event.target.value = "";
          }}
        />
      </section>

      <section>
        <h2>Thông tin</h2>
        <label>
          Mã đề (id)
          <input
            value={draft.id}
            onChange={(e) => set("id", e.target.value)}
            placeholder="paid-revenue"
          />
        </label>
        <div className="author-row">
          {LANGS.map((lang) => (
            <label key={lang}>
              Tiêu đề ({lang})
              <input
                value={draft.title[lang]}
                onChange={(e) => setPair("title", lang, e.target.value)}
              />
            </label>
          ))}
        </div>
        <div className="author-row">
          <label>
            Độ khó
            <select value={draft.difficulty} onChange={(e) => set("difficulty", e.target.value)}>
              {DIFFICULTIES.map((d) => (
                <option key={d}>{d}</option>
              ))}
            </select>
          </label>
          <label>
            Phút
            <input
              type="number"
              min={5}
              max={60}
              value={draft.minutes}
              onChange={(e) => set("minutes", e.target.value)}
            />
          </label>
          <label>
            Chủ đề
            <input
              value={draft.topic}
              onChange={(e) => set("topic", e.target.value)}
              placeholder="Aggregation"
            />
          </label>
          <label className="author-check">
            <input
              type="checkbox"
              checked={draft.ordered}
              onChange={(e) => set("ordered", e.target.checked)}
            />
            Thứ tự dòng có tính điểm
          </label>
        </div>
      </section>

      <section>
        <h2>Đề bài</h2>
        <div className="author-row">
          {LANGS.map((lang) => (
            <label key={lang}>
              Đề bài ({lang})
              <textarea
                rows={4}
                value={draft.prompt[lang]}
                onChange={(e) => setPair("prompt", lang, e.target.value)}
              />
            </label>
          ))}
        </div>
      </section>

      <section>
        <h2>Bảng dữ liệu</h2>
        {tables === null ? (
          <p>Đang tải…</p>
        ) : (
          <ul className="author-tables">
            {tables.map((table) => (
              <li key={table.name}>
                <label>
                  <input
                    type="checkbox"
                    checked={draft.tables.includes(table.name)}
                    onChange={() => toggleTable(table.name)}
                  />
                  <code>{table.name}</code>{" "}
                  <span className="author-muted">{table.columns.map((c) => c[0]).join(", ")}</span>
                </label>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section>
        <h2>Brief (đầu ra và quy tắc)</h2>
        {LANGS.map((lang) => (
          <fieldset key={lang}>
            <legend>{lang === "vi" ? "Tiếng Việt" : "English"}</legend>
            <label>
              Mục tiêu (mỗi dòng một câu)
              <textarea
                rows={2}
                value={draft.goal[lang]}
                onChange={(e) => setPair("goal", lang, e.target.value)}
              />
            </label>
            <label>
              Cột trả về (mỗi dòng: tên | mô tả, đúng thứ tự)
              <textarea
                rows={3}
                value={draft.returns[lang]}
                onChange={(e) => setPair("returns", lang, e.target.value)}
                placeholder="customer_id | Khách hàng."
              />
            </label>
            <label>
              Quy tắc (mỗi dòng một quy tắc)
              <textarea
                rows={3}
                value={draft.rules[lang]}
                onChange={(e) => setPair("rules", lang, e.target.value)}
              />
            </label>
            <label>
              Gợi ý (mỗi dòng một gợi ý, không bắt buộc)
              <textarea
                rows={2}
                value={draft.hints[lang]}
                onChange={(e) => setPair("hints", lang, e.target.value)}
              />
            </label>
          </fieldset>
        ))}
      </section>

      <section>
        <h2>Lời giải</h2>
        <label>
          Lời giải mẫu (SQL)
          <textarea
            className="author-code"
            rows={8}
            value={draft.solution}
            onChange={(e) => set("solution", e.target.value)}
          />
        </label>
        <label>
          Mã khởi đầu (không bắt buộc)
          <textarea
            className="author-code"
            rows={3}
            value={draft.starter}
            onChange={(e) => set("starter", e.target.value)}
          />
        </label>
      </section>

      <div className="author-actions">
        <button type="button" onClick={check} disabled={busy}>
          Kiểm tra
        </button>
        <button type="button" onClick={save} disabled={busy || !passed}>
          Lưu
        </button>
      </div>

      {problems.length > 0 && (
        <ul className="author-problems" role="alert">
          {problems.map((problem) => (
            <li key={problem}>{problem}</li>
          ))}
        </ul>
      )}

      {result && (
        <section>
          <h2>Kết quả lời giải ({result.row_count} dòng)</h2>
          <div className="author-result">
            <table>
              <thead>
                <tr>
                  {result.columns.map((column) => (
                    <th key={column}>{column}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {result.rows.map((row) => (
                  <tr key={row.map(String).join("|")}>
                    {row.map((cell, index) => {
                      const column = result.columns[index];
                      return <td key={column}>{cell === null ? "NULL" : String(cell)}</td>;
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {saved && <pre className="author-saved">{saved}</pre>}

      <button type="button" className="author-reset" onClick={() => setDraft(EMPTY)}>
        Xóa nháp
      </button>
    </main>
  );
}
