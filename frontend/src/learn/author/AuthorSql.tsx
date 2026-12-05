import { useEffect, useMemo, useRef, useState } from "react";
import { SqlEditor, type SqlSchema } from "../../SqlEditor";
import "./AuthorSql.css";

/** Authoring a SQL interview problem (spec 068). The YAML file is the problem: the left pane
 *  edits it, the right pane shows it as a learner sees it, and a learner's query runs on the
 *  sample data. Saving works on the local machine only (the server answers 403). */

type Lang = "vi" | "en";
const KEY = "chalkline.author.sql.yaml";

interface Table {
  name: string;
  columns: [string, string][];
  rows: number;
  sample: unknown[][];
}

/** Sample input of a table: the file's own data, or a data set's first rows. */
interface Input {
  columns: [string, string][];
  rows: unknown[][];
}

/** The draft the server reads from the YAML (returns as [column, description] pairs). */
interface Parsed {
  id: string;
  title: Record<Lang, string>;
  prompt: Record<Lang, string>;
  difficulty: string;
  minutes: number;
  topic: string;
  tables: string[];
  ordered: boolean;
  starter?: string;
  data?: Record<string, { columns: [string, string][]; rows: unknown[][] }>;
  brief: Record<Lang, { goal: string[]; returns: [string, string][]; rules: string[] }>;
}

interface Rows {
  columns: string[];
  rows: unknown[][];
  row_count: number;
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

function SampleTable({ name, input }: { name: string; input: Input }) {
  return (
    <div className="author-sample">
      <p className="author-muted">
        <code>{name}</code>
      </p>
      <div className="author-result">
        <table>
          <thead>
            <tr>
              {input.columns.map(([column, type]) => (
                <th key={column}>
                  {column} <span className="author-muted">{type}</span>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {input.rows.map((row) => (
              <tr key={row.map(String).join("|")}>
                {row.map((cell, index) => {
                  const column = input.columns[index]?.[0] ?? String(index);
                  return <td key={column}>{cell === null ? "NULL" : String(cell)}</td>;
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function ResultTable({ result }: { result: Rows }) {
  return (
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
      <p className="author-muted">
        {result.row_count} dòng
        {result.row_count > result.rows.length ? `, hiện ${result.rows.length}` : ""}
      </p>
    </div>
  );
}

export function AuthorSql() {
  const [text, setText] = useState(() => window.localStorage.getItem(KEY) ?? "");
  const [parsed, setParsed] = useState<Parsed | null>(null);
  const [problems, setProblems] = useState<string[]>([]);
  const [denied, setDenied] = useState(false);
  const [tables, setTables] = useState<Table[]>([]);
  const [lang, setLang] = useState<Lang>("vi");
  const [sql, setSql] = useState("");
  const [run, setRun] = useState<Rows | null>(null);
  // The text that last passed the check: saving needs the same text, checked again on the server.
  const [checked, setChecked] = useState<string | null>(null);
  const [checkedRows, setCheckedRows] = useState<Rows | null>(null);
  const [saved, setSaved] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const sqlStarted = useRef(false);

  useEffect(() => {
    call("GET", "/api/authoring/sql/tables").then(({ ok, status, data }) => {
      if (ok) setTables(data.tables);
      else if (status === 403) setDenied(true);
    });
  }, []);

  useEffect(() => {
    window.localStorage.setItem(KEY, text);
  }, [text]);

  // Read the YAML as the author types (a short pause), showing the problems or the problem.
  useEffect(() => {
    const timer = window.setTimeout(async () => {
      if (!text.trim()) {
        setParsed(null);
        setProblems([]);
        return;
      }
      const { ok, data } = await call("POST", "/api/authoring/sql/parse", { yaml: text });
      if (ok) {
        setParsed(data.draft);
        setProblems([]);
        if (!sqlStarted.current) {
          setSql(data.draft.starter ?? "");
          sqlStarted.current = true;
        }
      } else {
        setParsed(null);
        setProblems(reasons(data));
      }
    }, 400);
    return () => window.clearTimeout(timer);
  }, [text]);

  /** Each table the problem uses, with its sample input: the file's data, else the data set's rows. */
  const inputs = useMemo(() => {
    const byName = new Map(tables.map((table) => [table.name, table]));
    return (parsed?.tables ?? []).map((name): [string, Input] => {
      const own = parsed?.data?.[name];
      if (own) return [name, own];
      const data = byName.get(name);
      return [name, { columns: data?.columns ?? [], rows: data?.sample ?? [] }];
    });
  }, [parsed, tables]);

  const schema = useMemo<SqlSchema>(() => {
    const byName = new Map(tables.map((table) => [table.name, table]));
    return Object.fromEntries(
      (parsed?.tables ?? []).map((name) => {
        const columns = byName.get(name)?.columns ?? [];
        return [
          name,
          {
            self: { label: name, type: "class", detail: "Table" },
            children: columns.map(([column, type]) => ({
              label: column,
              type: "property",
              detail: type,
            })),
          },
        ];
      }),
    );
  }, [parsed, tables]);

  async function readFile(file: File) {
    setText(await file.text());
    setChecked(null);
    setCheckedRows(null);
    setSaved(null);
    sqlStarted.current = false;
  }

  async function runSql() {
    setBusy(true);
    const { ok, data } = await call("POST", "/api/authoring/sql/run", { yaml: text, sql });
    setBusy(false);
    if (ok) setRun(data);
    else {
      setRun(null);
      setProblems(reasons(data));
    }
  }

  async function check() {
    setBusy(true);
    setSaved(null);
    const { ok, data } = await call("POST", "/api/authoring/sql/check", { yaml: text });
    setBusy(false);
    if (ok) {
      setProblems([]);
      setCheckedRows(data);
      setChecked(text);
    } else {
      setChecked(null);
      setCheckedRows(null);
      setProblems(reasons(data));
    }
  }

  async function save() {
    setBusy(true);
    const { ok, data } = await call("POST", "/api/authoring/sql/save", { yaml: text });
    setBusy(false);
    if (ok) {
      setProblems([]);
      const brief = data.brief_check_ok ? "" : `\n\nKiểm tra brief:\n${data.brief_check}`;
      const init = data.interviews_init_ok
        ? "Đã tính đáp án (interviews-init)."
        : `interviews-init lỗi, chạy lại bằng tay:\n${data.interviews_init}`;
      setSaved(`Đã lưu ${data.saved} vào ${data.file}. ${init}${brief}`);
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

  const canSave = checked !== null && checked === text;
  const brief = parsed?.brief[lang];

  return (
    <main className="author-sql">
      <header className="author-top">
        <h1>Tạo đề SQL</h1>
        <label className="author-file">
          Mở file YAML
          <input
            type="file"
            accept=".yaml,.yml"
            onChange={(event) => {
              const file = event.target.files?.[0];
              if (file) void readFile(file);
              event.target.value = "";
            }}
          />
        </label>
      </header>

      <div className="author-split">
        <section className="author-pane">
          <h2>File</h2>
          <textarea
            className="author-yaml"
            spellCheck={false}
            value={text}
            onChange={(event) => {
              setText(event.target.value);
              setChecked(null);
              setCheckedRows(null);
              setSaved(null);
            }}
            placeholder="Dán nội dung file YAML vào đây, hoặc mở file ở trên."
          />
        </section>

        <section className="author-pane">
          <div className="author-pane-head">
            <h2>Học viên sẽ thấy</h2>
            <fieldset className="author-lang">
              <legend className="author-muted">Ngôn ngữ</legend>
              {(["vi", "en"] as Lang[]).map((code) => (
                <button
                  key={code}
                  type="button"
                  aria-pressed={lang === code}
                  onClick={() => setLang(code)}
                >
                  {code.toUpperCase()}
                </button>
              ))}
            </fieldset>
          </div>

          {parsed && brief ? (
            <div className="author-preview">
              <h3>{parsed.title[lang]}</h3>
              <p className="author-muted">
                {parsed.difficulty} · {parsed.minutes} phút · {parsed.topic} · bảng{" "}
                {parsed.tables.join(", ")}
              </p>
              <p>{parsed.prompt[lang]}</p>
              <h4>Dữ liệu đầu vào</h4>
              {inputs.map(([name, input]) => (
                <SampleTable key={name} name={name} input={input} />
              ))}
              <ul>
                {brief.goal.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
              <table className="author-returns">
                <thead>
                  <tr>
                    <th>Cột</th>
                    <th>Nội dung</th>
                  </tr>
                </thead>
                <tbody>
                  {brief.returns.map(([column, description]) => (
                    <tr key={column}>
                      <td>
                        <code>{column}</code>
                      </td>
                      <td>{description}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <ul>
                {brief.rules.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>

              <div className="author-editor">
                <SqlEditor initialValue={sql} value={sql} onChange={setSql} schema={schema} />
              </div>
              <div className="author-actions">
                <button type="button" onClick={runSql} disabled={busy || !sql.trim()}>
                  Chạy thử
                </button>
              </div>
              {run && <ResultTable result={run} />}
              {checkedRows && checked === text && (
                <section>
                  <h4>Kết quả mong đợi</h4>
                  <ResultTable result={checkedRows} />
                </section>
              )}
            </div>
          ) : (
            <p className="author-muted">Chưa có đề hợp lệ để hiển thị.</p>
          )}
        </section>
      </div>

      {problems.length > 0 && (
        <ul className="author-problems" role="alert">
          {problems.map((problem) => (
            <li key={problem}>{problem}</li>
          ))}
        </ul>
      )}

      <div className="author-actions">
        <button type="button" onClick={check} disabled={busy || !parsed}>
          Kiểm tra lời giải
        </button>
        <button type="button" onClick={save} disabled={busy || !canSave}>
          Lưu
        </button>
      </div>

      {saved && <pre className="author-saved">{saved}</pre>}
    </main>
  );
}
