import { EditorView } from "@codemirror/view";
import { type CSSProperties, useEffect, useMemo, useRef, useState } from "react";
import { Dialog } from "../../Dialog";
import { SqlEditor, type SqlSchema } from "../../SqlEditor";
import { SampleRowsTable } from "../../content/ResultComparison";
import type { ExpectedOutput } from "../../content/adapters";
import { PageActions } from "../PageActions";
import { type Brief, BriefView } from "../interviews/Brief";
import { ProblemData, type ProblemTable } from "../interviews/ProblemData";
import { TOPICS_VI } from "../interviews/topicsVi";
import { hrefOf } from "../router";
import { AuthorHeader } from "./AuthorHeader";
import { AuthorToolbar } from "./AuthorWorkflow";
import { type Issue, YamlEditor } from "./YamlEditor";
import "../code-surface.css";
import "./AuthorSql.css";

const KEY = "chalkline.author.sql.yaml";
const copy = {
  table: "Bảng",
  column: "Tên cột",
  type: "Kiểu dữ liệu",
  sample: "Dữ liệu mẫu",
  hint: "Gợi ý",
};
type Draft = {
  id: string;
  title: { vi: string };
  brief: Brief;
  difficulty: string;
  minutes: number;
  topic: string;
  tables: string[];
  data?: Record<string, ProblemTable>;
  hints: Record<"vi" | "en", string[]>;
  ordered: boolean;
  solution: string;
  solutions?: Partial<Record<"postgres" | "sqlite" | "pandas" | "pyspark", string>>;
  entry?: string;
  starter?: string;
};
type Reference = { id?: string; solution: string };
type Report = { name: string; passed: boolean; error?: string };
type EngineCheck = { label: string; sample_passed: boolean; hidden: Report[] };
class RequestError extends Error {
  constructor(
    public issues: Issue[],
    public status: number,
    public reference?: Reference,
  ) {
    super(issues[0]?.message);
  }
}
async function request(action: string, body?: object, signal?: AbortSignal) {
  const res = await fetch(`/api/authoring/sql/${action}`, {
    method: body ? "POST" : "GET",
    headers: body ? { "Content-Type": "application/json" } : undefined,
    body: body ? JSON.stringify(body) : undefined,
    signal,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const d = data.detail;
    throw new RequestError(
      d?.diagnostics ??
        (
          d?.problems ?? [
            d?.message ?? (typeof d === "string" ? d : `Yêu cầu thất bại (${res.status})`),
          ]
        ).map((message: string) => ({ message, line: d?.line, column: d?.column, kind: d?.kind })),
      res.status,
      d?.reference,
    );
  }
  return data;
}
function issuesOf(error: unknown): Issue[] {
  return error instanceof RequestError ? error.issues : [{ message: String(error) }];
}
function locate(issue: Issue, text: string): Issue {
  if (issue.line) return issue;
  const field = issue.message.match(/^(?:unknown keys: )?([a-zA-Z_]+)/)?.[1];
  const n = text.split("\n").findIndex((line) => line.startsWith(`${field}:`));
  return { ...issue, line: n < 0 ? undefined : n + 1 };
}
const levels: Record<string, string> = { Easy: "Dễ", Medium: "Trung bình", Hard: "Khó" };
export function AuthorSql() {
  const [saved, setSaved] = useState(() => localStorage.getItem(KEY) ?? "");
  const [text, setText] = useState(saved);
  const [name, setName] = useState(() => localStorage.getItem(`${KEY}.name`) ?? "");
  const [preview, setPreview] = useState<{ draft: Draft; source: string } | null>(null);
  const [template, setTemplate] = useState<{ yaml: string; title: string; hints: string[] } | null>(
    null,
  );
  const [showExample, setShowExample] = useState(!saved.trim());
  const [tables, setTables] = useState<Record<string, ProblemTable>>({});
  const [issues, setIssues] = useState<Issue[]>([]);
  const [notice, setNotice] = useState("");
  const [saveResult, setSaveResult] = useState<{
    success: boolean;
    title: string;
    detail: string;
  } | null>(null);
  const [pending, setPending] = useState("");
  const [loading, setLoading] = useState(false);
  const [denied, setDenied] = useState(false);
  const [validated, setValidated] = useState("");
  const [published, setPublished] = useState("");
  const [expected, setExpected] = useState<ExpectedOutput>();
  const [rows, setRows] = useState<ProblemTable["rows"]>();
  const [columns, setColumns] = useState<string[]>([]);
  const [reports, setReports] = useState<Report[]>([]);
  const [reference, setReference] = useState<{ source: string; value: Reference } | null>(null);
  const [sql, setSql] = useState("");
  const [learnerSql, setLearnerSql] = useState("");
  const [testing, setTesting] = useState(false);
  const [learner, setLearner] = useState(false);
  const [confirm, setConfirm] = useState(false);
  const [tab, setTab] = useState("editor");
  const [share, setShare] = useState(40);
  const file = useRef<HTMLInputElement>(null);
  const editor = useRef<EditorView | null>(null);
  const current = useRef(text);
  const op = useRef(0);
  const split = useRef<HTMLDivElement>(null);
  const draft = preview?.draft;
  const schema = useMemo<SqlSchema>(
    () =>
      Object.fromEntries(
        (draft?.tables ?? []).map((name) => [
          name,
          {
            self: { label: name, type: "class", detail: "Bảng" },
            children:
              (draft?.data?.[name] ?? tables[name])?.columns.map(([label, detail]) => ({
                label,
                detail,
                type: "property",
              })) ?? [],
          },
        ]),
      ),
    [draft, tables],
  );
  const valid = !!text && preview?.source === text && !loading;
  const canEditSolution = !!reference && reference.source === text && !loading;
  const isPublished = !!text && published === text;
  const checked = !!text && validated === text;
  const dirty = text !== saved && !isPublished;
  function clearOutput() {
    setRows(undefined);
    setReports([]);
  }
  function edit(value: string) {
    if (value === current.current) return;
    current.current = value;
    op.current++;
    setText(value);
    setShowExample(!value.trim());
    setPending("");
    setIssues([]);
    setNotice("");
    setSaveResult(null);
    setValidated("");
    setPublished("");
    setConfirm(false);
    clearOutput();
    setLoading(!!value.trim());
  }
  useEffect(() => {
    const c = new AbortController();
    request("tables", undefined, c.signal)
      .then((data) => {
        setTemplate(data.template);
        setTables(
          Object.fromEntries(
            data.tables.map((t: ProblemTable & { name: string; sample: ProblemTable["rows"] }) => [
              t.name,
              { columns: t.columns, rows: t.sample },
            ]),
          ),
        );
      })
      .catch((e) => {
        if (!c.signal.aborted) {
          setIssues(issuesOf(e));
          setDenied(e.status === 403);
        }
      });
    return () => c.abort();
  }, []);
  useEffect(() => {
    if (!text.trim()) {
      setLoading(false);
      return;
    }
    const c = new AbortController();
    setLoading(true);
    const timer = setTimeout(
      () =>
        request("parse", { yaml: text }, c.signal)
          .then((data) => {
            if (c.signal.aborted) return;
            setPreview({ draft: data.draft, source: text });
            setExpected(data.expected);
            setReference({ source: text, value: data.draft });
            setIssues([]);
          })
          .catch((e) => {
            if (c.signal.aborted) return;
            if (e instanceof RequestError && e.reference)
              setReference({ source: text, value: e.reference });
            setIssues(issuesOf(e).map((i) => locate(i, text)));
          })
          .finally(() => {
            if (!c.signal.aborted) setLoading(false);
          }),
      300,
    );
    return () => {
      clearTimeout(timer);
      c.abort();
    };
  }, [text]);
  useEffect(() => {
    setSql(reference?.value.solution ?? "");
  }, [reference?.value.solution]);
  useEffect(() => {
    if (!dirty) return;
    const warn = (e: BeforeUnloadEvent) => {
      e.preventDefault();
      e.returnValue = "";
    };
    window.addEventListener("beforeunload", warn);
    return () => window.removeEventListener("beforeunload", warn);
  }, [dirty]);
  async function open(f?: File) {
    if (!f || pending === "save") return;
    if (!/\.ya?ml$/i.test(f.name)) {
      setNotice("Chọn tệp .yaml hoặc .yml.");
      return;
    }
    if (dirty && !window.confirm("Thay nội dung chưa lưu bằng tệp mới?")) return;
    try {
      const value = await f.text();
      edit(value);
      setName(f.name);
      setTab("editor");
    } catch (e) {
      setNotice(String(e));
    }
  }
  function openTemplate() {
    if (!template || (text.trim() && !window.confirm("Thay nội dung đang soạn bằng đề YAML mẫu?")))
      return;
    edit(template.yaml);
    setName("TEMPLATE.yaml");
    setShowExample(false);
    setLearner(false);
    setTab("editor");
  }
  function saveDraft() {
    try {
      localStorage.setItem(KEY, text);
      localStorage.setItem(`${KEY}.name`, name);
      setSaved(text);
      setSaveResult({
        success: true,
        title: "Đã lưu bản nháp",
        detail: "Bạn có thể mở lại bản nháp trên trình duyệt này.",
      });
    } catch {
      setSaveResult({
        success: false,
        title: "Không lưu được bản nháp",
        detail: "Trình duyệt không thể ghi bản nháp. Nội dung vẫn còn trong trình soạn thảo.",
      });
    }
  }
  function showTests() {
    setTesting(true);
    setTab("testing");
    setLearner(false);
  }
  function simulate() {
    setLearner(!learner);
    setLearnerSql(draft?.starter ?? `SELECT * FROM ${draft?.tables[0]};`);
    clearOutput();
    setTab("preview");
  }
  async function action(kind: "check" | "run" | "test" | "solution" | "save") {
    const tryingSql = !learner && (kind === "solution" || kind === "run");
    if (pending || (tryingSql ? !canEditSolution : !valid)) return;
    const token = ++op.current;
    setPending(kind);
    if (kind === "save") setSaveResult(null);
    if (valid) setIssues([]);
    setNotice("");
    clearOutput();
    try {
      const data = await request(kind, { yaml: text, sql: learner ? learnerSql : sql, learner });
      if (op.current !== token) return;
      if (kind === "solution") {
        edit(data.yaml);
        setNotice("Đã cập nhật lời giải trong YAML.");
        return;
      }
      if (kind === "save") {
        const topic = draft?.topic.trim();
        setPublished(text);
        setSaveResult({
          success: true,
          title: "Xuất bản thành công",
          detail: topic ? `Chủ đề: ${TOPICS_VI[topic] ?? topic}` : "Đề đã có trong SQL Practice.",
        });
        return;
      }
      const engineChecks: EngineCheck[] = Object.values(data.engine_checks ?? {});
      if (kind === "check") {
        setValidated(text);
        setExpected({ ...data, ordered: draft?.ordered ?? false });
        setNotice(
          engineChecks.length
            ? `Đã kiểm tra trên DuckDB, ${engineChecks.map((check) => check.label).join(", ")}.`
            : "Đã xác nhận lời giải và toàn bộ bộ kiểm thử.",
        );
      } else {
        setRows(data.rows);
        setColumns(data.columns);
      }
      const grade = kind === "check" ? data.grading : data;
      if (grade.sample_passed !== undefined) {
        if (kind !== "check")
          setNotice(
            grade.verdict === "incorrect" || !grade.sample_passed
              ? "Kiểm thử chưa đạt."
              : "Kiểm thử đạt.",
          );
        setReports([
          { name: "Sample data", passed: grade.sample_passed },
          ...(grade.hidden ?? []),
          ...engineChecks.flatMap((check) =>
            [{ name: "Sample data", passed: check.sample_passed }, ...check.hidden].map(
              (report) => ({ ...report, name: `${check.label} · ${report.name}` }),
            ),
          ),
        ]);
      }
    } catch (e) {
      if (op.current === token) {
        setIssues(
          issuesOf(e).map((i) =>
            locate({ ...i, kind: i.kind ?? (kind === "check" ? "semantic" : undefined) }, text),
          ),
        );
        if (kind === "check") setValidated("");
        if (kind === "save") {
          setSaveResult({
            success: false,
            title: "Xuất bản thất bại",
            detail:
              e instanceof RequestError
                ? issuesOf(e)
                    .map((issue) => issue.message)
                    .join("\n")
                : "Không nhận được phản hồi từ máy chủ. Hãy kiểm tra kết nối.",
          });
        }
      }
    } finally {
      if (op.current === token) setPending("");
    }
  }
  function jump(issue: Issue) {
    if (!issue.line) return;
    setLearner(false);
    setTab("editor");
    requestAnimationFrame(() => {
      const v = editor.current;
      if (v) {
        const l = v.state.doc.line(Math.min(issue.line ?? 1, v.state.doc.lines));
        const anchor = Math.min(l.to, l.from + (issue.column ?? 1) - 1);
        v.dispatch({
          selection: { anchor },
          effects: EditorView.scrollIntoView(anchor, { y: "center" }),
        });
        v.focus();
      }
    });
  }
  const filename = name || `${draft?.id ?? "de-sql"}.yaml`;
  const output = (
    <>
      {reports.length > 0 && (
        <ul className="studio-reports">
          {reports.map((r) => (
            <li key={r.name}>
              <b data-pass={r.passed}>{r.passed ? "Passed" : "Failed"}</b> {r.name}
              {!r.passed && ` · ${r.error ?? "Kết quả khác đáp án mẫu."}`}
            </li>
          ))}
        </ul>
      )}
      {rows && <SampleRowsTable title="Kết quả truy vấn" columns={columns} rows={rows} />}
    </>
  );
  if (denied)
    return (
      <main className="studio ui">
        <AuthorHeader language="sql" />
        <div className="studio-toolbar studio-panehead">
          <PageActions placement="toolbar" />
        </div>
        <div className="studio-denied">
          <p>Đăng nhập tài khoản tác giả để mở Studio.</p>
        </div>
      </main>
    );
  const badgeState = isPublished ? "published" : checked ? "checked" : dirty ? "dirty" : "draft";
  const statusTone =
    pending || loading
      ? "busy"
      : issues.length > 0
        ? "error"
        : isPublished || checked || valid
          ? "ok"
          : "idle";
  return (
    <main className="studio studio-sql ui" data-tab={tab} data-learner={learner}>
      <AuthorHeader language="sql" />
      <AuthorToolbar
        highlightCheck
        showSteps
        checking={pending === "check"}
        checked={checked || isPublished}
        openTemplate={template && !pending ? openTemplate : undefined}
        saveDraft={text && !pending ? saveDraft : undefined}
        check={valid && !pending && !isPublished ? () => void action("check") : undefined}
        publish={checked && !isPublished && !pending ? () => setConfirm(true) : undefined}
      />
      <div className="studio-feedback" aria-live="polite" aria-atomic="true">
        {pending === "save" ? (
          <div className="studio-result">
            <strong>Đang xuất bản…</strong>
          </div>
        ) : saveResult ? (
          <div className="studio-result" data-success={saveResult.success}>
            <strong>{saveResult.title}</strong>
            <span>{saveResult.detail}</span>
            {isPublished && draft && (
              <a href={hrefOf({ name: "practice", area: "interviews", item: draft.id })}>
                Mở đề vừa xuất bản →
              </a>
            )}
          </div>
        ) : null}
      </div>
      <div className="studio-body">
        <nav className="studio-mobile" aria-label="Khung làm việc SQL">
          {[
            ["editor", "Soạn YAML"],
            ["preview", "Xem trước"],
            ["testing", "Kiểm thử"],
          ].map(([key, label]) => (
            <button
              type="button"
              key={key}
              aria-pressed={tab === key}
              onClick={() => {
                setTab(key);
                if (key === "testing") showTests();
                if (key === "editor") setLearner(false);
              }}
            >
              {label}
            </button>
          ))}
        </nav>
        <div
          className="studio-work"
          ref={split}
          style={{ "--share": `${share}%` } as CSSProperties}
        >
          <section className="studio-preview">
            <div className="studio-panehead">
              <h2>{learner ? "Chế độ học viên" : "Bản xem trước"}</h2>
              <button type="button" disabled={(!valid && !learner) || !!pending} onClick={simulate}>
                {learner ? "Về Studio" : "Thử làm bài"}
              </button>
            </div>
            <div className="studio-reader">
              {draft ? (
                <>
                  <article className="studio-description">
                    <div className="studio-meta">
                      <span>{levels[draft.difficulty]}</span>
                      {draft.topic} · {draft.minutes} phút
                    </div>
                    <h3>{draft.title.vi}</h3>
                    {!learner &&
                      draft.entry &&
                      (draft.solutions?.pandas || draft.solutions?.pyspark) && (
                        <p>
                          Hàm nộp bài pandas / PySpark <code>{draft.entry}</code>
                        </p>
                      )}
                    {preview?.source !== text && (
                      <p className="studio-warning">Đang hiển thị bản hợp lệ gần nhất.</p>
                    )}
                    <BriefView brief={draft.brief} language="vi" />
                    <ProblemData
                      exercise={draft}
                      lang="vi"
                      tableOf={(n) => draft.data?.[n] ?? tables[n] ?? { columns: [], rows: [] }}
                      copy={copy}
                      expected={expected}
                    />
                  </article>
                  {learner && (
                    <div className="studio-learner-sql">
                      <h4>SQL của bạn</h4>
                      <SqlEditor
                        schema={schema}
                        lineNumbers
                        readOnly={!!pending}
                        initialValue={learnerSql}
                        value={learnerSql}
                        onChange={(v) => {
                          setLearnerSql(v);
                          clearOutput();
                        }}
                      />
                      <div className="studio-tools">
                        <button
                          type="button"
                          disabled={!valid || !!pending}
                          onClick={() => action("run")}
                        >
                          Chạy SQL
                        </button>
                        <button
                          type="button"
                          disabled={!valid || !!pending}
                          onClick={() => action("test")}
                        >
                          Nộp thử
                        </button>
                      </div>
                      {output}
                    </div>
                  )}
                </>
              ) : (
                <div className="studio-empty" data-tone={issues.length ? "error" : undefined}>
                  <div className="studio-empty-icon" aria-hidden="true">
                    <svg
                      viewBox="0 0 24 24"
                      width="20"
                      height="20"
                      aria-hidden="true"
                      fill="none"
                      stroke="currentColor"
                      strokeWidth="1.7"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                    >
                      <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
                      <path d="M14 2v6h6M8 13h8M8 17h5" />
                    </svg>
                  </div>
                  <strong>
                    {loading
                      ? "Đang đọc YAML…"
                      : issues.length
                        ? "YAML có lỗi cần sửa"
                        : "Bắt đầu soạn đề SQL"}
                  </strong>
                  <p>
                    {loading
                      ? "Hệ thống đang kiểm tra cú pháp và dựng bản xem trước."
                      : issues.length
                        ? "Chọn dòng lỗi ở bên dưới để nhảy thẳng tới vị trí cần sửa trong trình soạn."
                        : "Mở đề mẫu, tải tệp .yaml hoặc dán nội dung vào khung bên phải để xem trước đề như học viên."}
                  </p>
                  {!loading && !issues.length && (
                    <>
                      <div className="studio-empty-actions">
                        <button
                          type="button"
                          className="btn btn-primary btn-small"
                          disabled={!template || !!pending}
                          onClick={openTemplate}
                        >
                          Mở đề mẫu
                        </button>
                        <button
                          type="button"
                          className="btn btn-small"
                          disabled={!!pending}
                          onClick={() => file.current?.click()}
                        >
                          Tải tệp YAML
                        </button>
                      </div>
                      <div className="studio-schema-chips">
                        <code>id · title · brief</code>
                        <code>tables · data</code>
                        <code>solution · tests</code>
                      </div>
                    </>
                  )}
                </div>
              )}
            </div>
          </section>
          <input
            className="studio-divider"
            type="range"
            aria-label="Tỷ lệ chiều rộng bản xem trước"
            min="30"
            max="65"
            value={share}
            onChange={(e) => setShare(+e.target.value)}
            onPointerDown={(e) => {
              e.preventDefault();
              e.currentTarget.setPointerCapture(e.pointerId);
            }}
            onPointerMove={(e) => {
              if (e.currentTarget.hasPointerCapture(e.pointerId) && split.current) {
                const box = split.current.getBoundingClientRect();
                setShare(Math.max(30, Math.min(65, ((e.clientX - box.left) * 100) / box.width)));
              }
            }}
          />
          <section
            className="studio-source"
            onDragOver={(e) => e.preventDefault()}
            onDropCapture={(e) => {
              if (e.dataTransfer.files.length) {
                e.preventDefault();
                e.stopPropagation();
                void open(e.dataTransfer.files[0]);
              }
            }}
          >
            <div className="studio-panehead studio-file">
              <h2 className="studio-filetab">
                <span aria-hidden="true">YAML</span> <code title={filename}>{filename}</code>
              </h2>
              <div className="studio-file-tools">
                <input
                  ref={file}
                  type="file"
                  hidden
                  accept=".yaml,.yml"
                  onChange={(e) => {
                    void open(e.target.files?.[0]);
                    e.target.value = "";
                  }}
                />
                <span className="studio-badge" data-state={badgeState}>
                  {isPublished
                    ? "Đã xuất bản"
                    : checked
                      ? "Đã xác nhận"
                      : dirty
                        ? "Chưa lưu"
                        : "Bản nháp"}
                </span>
                <button type="button" disabled={!!pending} onClick={() => file.current?.click()}>
                  Mở YAML
                </button>
              </div>
            </div>
            {template && (
              <details
                className="studio-example"
                open={showExample}
                onToggle={(e) => setShowExample(e.currentTarget.open)}
              >
                <summary>Gợi ý mẫu</summary>
                <p>Ví dụ cho đề “{template.title}”</p>
                <ul>
                  {template.hints.map((hint) => (
                    <li key={hint}>{hint}</li>
                  ))}
                </ul>
                <button type="button" disabled={!!pending} onClick={openTemplate}>
                  Mở đề YAML mẫu
                </button>
              </details>
            )}
            <YamlEditor
              locked={pending === "save"}
              value={text}
              onEdit={edit}
              editor={editor}
              issues={issues}
            />
          </section>
        </div>
        {!learner && (
          <section className="studio-testing">
            <div className="studio-panehead" data-open={testing ? "true" : undefined}>
              <button
                type="button"
                aria-expanded={testing}
                onClick={() => {
                  setTesting(!testing);
                  setTab(testing ? "editor" : "testing");
                }}
              >
                <span aria-hidden="true">{testing ? "▾" : "▸"}</span> Thử lời giải
              </button>
              <small>SQL · DuckDB</small>
            </div>
            {testing && (
              <div className="studio-testbody">
                <SqlEditor
                  schema={schema}
                  lineNumbers
                  readOnly={!!pending}
                  initialValue={sql}
                  value={sql}
                  onChange={(v) => {
                    setSql(v);
                    clearOutput();
                  }}
                />
                <div className="studio-tools">
                  <button
                    type="button"
                    disabled={!canEditSolution || !!pending}
                    onClick={() => action("run")}
                  >
                    Chạy dữ liệu mẫu
                  </button>
                  <button
                    type="button"
                    disabled={!valid || !!pending}
                    onClick={() => action("test")}
                  >
                    Chạy tất cả kiểm thử
                  </button>
                  <button
                    type="button"
                    disabled={!canEditSolution || !!pending || sql === reference?.value.solution}
                    onClick={() => action("solution")}
                  >
                    Cập nhật YAML
                  </button>
                </div>
                {output}
              </div>
            )}
          </section>
        )}
        {!!issues.length && (
          <ul className="studio-errors" role="alert">
            {issues.map((i) => (
              <li key={i.message}>
                <button type="button" onClick={() => jump(i)}>
                  {i.kind === "syntax"
                    ? "Cú pháp YAML · "
                    : i.kind === "schema"
                      ? "Cấu trúc · "
                      : i.kind === "semantic"
                        ? "Nội dung · "
                        : ""}
                  {i.line ? `Dòng ${i.line}${i.column ? `, cột ${i.column}` : ""} · ` : ""}
                  {i.message}
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>
      <footer className="studio-statusbar">
        <output className="studio-status" data-tone={statusTone}>
          {pending
            ? {
                check: "Đang kiểm tra…",
                test: "Đang chấm…",
                save: "Đang xuất bản…",
                solution: "Đang cập nhật…",
                run: "Đang chạy SQL…",
              }[pending]
            : loading
              ? "Đang đọc YAML…"
              : notice ||
                (issues.length ? "Cần xử lý lỗi" : valid ? "YAML hợp lệ" : "Chờ nội dung YAML")}
        </output>
        <span className="studio-statusbar-hint">Kéo thả .yaml · Tab thụt dòng</span>
      </footer>
      <Dialog open={confirm} title="Xuất bản đề SQL?" onClose={() => setConfirm(false)}>
        <h3>{draft?.title.vi}</h3>
        <code>{draft?.id}</code>
        <p>YAML, lời giải mẫu và các bộ kiểm thử đã đạt. Đề sẽ xuất hiện trong SQL Practice.</p>
        <div className="studio-tools">
          <button type="button" onClick={() => setConfirm(false)}>
            Quay lại
          </button>
          <button
            type="button"
            className="primary"
            onClick={() => {
              setConfirm(false);
              void action("save");
            }}
          >
            Xác nhận xuất bản
          </button>
        </div>
      </Dialog>
    </main>
  );
}
