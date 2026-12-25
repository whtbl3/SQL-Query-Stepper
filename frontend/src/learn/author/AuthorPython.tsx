import type { EditorView } from "@codemirror/view";
import { type CSSProperties, useEffect, useRef, useState } from "react";
import { Dialog } from "../../Dialog";
import { PythonEditor } from "../../PythonEditor";
import { TOPICS_VI } from "../interviews/topicsVi";
import { hrefOf } from "../router";
import { AuthorHeader } from "./AuthorHeader";
import { AuthorToolbar } from "./AuthorWorkflow";
import { YamlEditor } from "./YamlEditor";
import "../code-surface.css";
import "./AuthorSql.css";

const DRAFT_KEY = "chalkline.author.python.yaml";
const LEVELS: Record<string, string> = { Easy: "Dễ", Medium: "Trung bình", Hard: "Khó" };

type TestReport = { name: string; passed: boolean; error?: string };
type TestCase = { name: string; args: unknown[]; expected: unknown };
type ParsedPythonDraft = {
  id: string;
  title: string;
  description: string;
  topic: string;
  difficulty: string;
  minutes: number;
  function: string;
  parameters: string[];
  starter: string;
  solution: string;
  tests: TestCase[];
};
type Checked = { title: string; description: string; topic: string; tests: TestReport[] };
type Published = { id: string; topic: string };
type Failure = { problems?: string[]; tests?: TestReport[] };

class StudioError extends Error {
  constructor(
    message: string,
    readonly status: number,
    readonly detail?: Failure,
  ) {
    super(message);
  }
}

async function request<T>(endpoint: string, body?: object, signal?: AbortSignal): Promise<T> {
  const response = await fetch(`/api/authoring/python/${endpoint}`, {
    method: body === undefined ? "GET" : "POST",
    headers: body === undefined ? undefined : { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
    signal,
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = data.detail;
    const message =
      typeof detail === "string"
        ? detail
        : (detail?.problems?.join("\n") ?? detail?.[0]?.msg ?? "Yêu cầu thất bại.");
    throw new StudioError(message, response.status, detail);
  }
  return data;
}

function readDraft(key = DRAFT_KEY) {
  try {
    return localStorage.getItem(key) ?? "";
  } catch {
    return "";
  }
}

export function AuthorPython() {
  const [saved, setSaved] = useState(readDraft);
  const [yaml, setYaml] = useState(saved);
  const [name, setName] = useState(() => readDraft(`${DRAFT_KEY}.name`));
  const [template, setTemplate] = useState("");
  const [preview, setPreview] = useState<{ draft: ParsedPythonDraft; source: string } | null>(null);
  const [loading, setLoading] = useState(false);
  const [panel, setPanel] = useState<"editor" | "preview" | "testing">("editor");
  const [testing, setTesting] = useState(false);
  const [learner, setLearner] = useState(false);
  const [code, setCode] = useState("");
  const [learnerCode, setLearnerCode] = useState("");
  const [checked, setChecked] = useState<Checked | null>(null);
  const [published, setPublished] = useState<Published | null>(null);
  const [reports, setReports] = useState<TestReport[]>([]);
  const [notice, setNotice] = useState("");
  const [error, setError] = useState("");
  const [denied, setDenied] = useState(false);
  const [pending, setPending] = useState<"check" | "run" | "solution" | "save" | "open" | null>(
    null,
  );
  const [confirm, setConfirm] = useState(false);
  const [share, setShare] = useState(40);
  const editor = useRef<EditorView | null>(null);
  const file = useRef<HTMLInputElement>(null);
  const split = useRef<HTMLDivElement>(null);

  const draft = preview?.draft;
  const valid = !!yaml.trim() && preview?.source === yaml && !loading;

  useEffect(() => {
    const controller = new AbortController();
    request<{ yaml: string }>("template", undefined, controller.signal).then(
      (data) => setTemplate(data.yaml),
      (reason: unknown) => {
        if (controller.signal.aborted) return;
        if (reason instanceof StudioError && reason.status === 403) setDenied(true);
        else setError(reason instanceof Error ? reason.message : "Không tải được đề mẫu.");
      },
    );
    return () => controller.abort();
  }, []);

  useEffect(() => {
    if (!yaml.trim()) {
      setLoading(false);
      setPreview(null);
      setCode("");
      return;
    }
    const controller = new AbortController();
    setLoading(true);
    const timer = window.setTimeout(() => {
      request<ParsedPythonDraft>("parse", { yaml }, controller.signal)
        .then((data) => {
          if (controller.signal.aborted) return;
          setPreview({ draft: data, source: yaml });
          setCode(data.solution);
          setError("");
        })
        .catch((reason: unknown) => {
          if (controller.signal.aborted) return;
          if (reason instanceof StudioError && reason.status === 403) {
            setDenied(true);
            return;
          }
          setError(reason instanceof Error ? reason.message : "YAML không hợp lệ.");
        })
        .finally(() => {
          if (!controller.signal.aborted) setLoading(false);
        });
    }, 300);
    return () => {
      window.clearTimeout(timer);
      controller.abort();
    };
  }, [yaml]);

  function edit(value: string) {
    setYaml(value);
    setChecked(null);
    setPublished(null);
    setReports([]);
    setNotice("");
    setError("");
    setLoading(!!value.trim());
  }

  function saveDraft() {
    try {
      localStorage.setItem(DRAFT_KEY, yaml);
      localStorage.setItem(`${DRAFT_KEY}.name`, name);
      setSaved(yaml);
      setError("");
      setNotice("Đã lưu bản nháp trên trình duyệt.");
    } catch {
      setError("Không lưu được bản nháp trên trình duyệt.");
    }
  }

  async function openYaml(selected?: File) {
    if (!selected || pending) return;
    if (!/\.ya?ml$/i.test(selected.name)) {
      setError("Chọn tệp .yaml hoặc .yml.");
      return;
    }
    if (yaml !== saved && !published && !window.confirm("Thay nội dung chưa lưu bằng tệp mới?"))
      return;
    setPending("open");
    try {
      edit(await selected.text());
      setName(selected.name);
      setLearner(false);
      setPanel("editor");
    } catch {
      setError("Không đọc được tệp YAML.");
    } finally {
      setPending(null);
    }
  }

  async function run(action: "check" | "save" | "run" | "solution") {
    if (pending || !yaml.trim()) return;
    if (action === "save" && (!checked || published)) return;
    if ((action === "run" || action === "solution") && !valid) return;
    setPending(action);
    setError("");
    setNotice("");
    if (action === "check") setPanel("preview");
    try {
      if (action === "check") {
        setChecked(null);
        setReports([]);
        const result = await request<Checked>("check", { yaml });
        setChecked(result);
        setReports(result.tests);
        setNotice("Lời giải đã qua tất cả bộ kiểm thử.");
      } else if (action === "run") {
        setReports([]);
        const activeCode = learner ? learnerCode : code;
        const result = await request<{ passed_all: boolean; tests: TestReport[] }>("run", {
          yaml,
          code: activeCode,
        });
        setReports(result.tests);
        setNotice(
          result.passed_all
            ? "Tất cả kiểm thử đều đạt."
            : "Một số kiểm thử chưa đạt. Xem chi tiết bên dưới.",
        );
      } else if (action === "solution") {
        const result = await request<{ yaml: string }>("solution", { yaml, code });
        edit(result.yaml);
        setNotice("Đã cập nhật lời giải trong YAML.");
      } else {
        const result = await request<Published>("save", { yaml });
        setPublished(result);
        setNotice("Xuất bản thành công.");
      }
    } catch (reason) {
      if (reason instanceof StudioError && reason.detail?.tests) {
        setChecked(null);
        setReports(reason.detail.tests);
      }
      const message = reason instanceof Error ? reason.message : "Yêu cầu thất bại.";
      setError(action === "save" ? `Xuất bản thất bại. ${message}` : message);
    } finally {
      setPending(null);
    }
  }

  function openTemplate() {
    if (yaml.trim() && !window.confirm("Thay nội dung đang soạn bằng đề mẫu?")) return;
    edit(template);
    setName("TEMPLATE.yaml");
    setLearner(false);
    setPanel("editor");
    editor.current?.focus();
  }

  function simulate() {
    if (!learner && draft) setLearnerCode(draft.starter);
    setLearner((prev) => !prev);
    setReports([]);
    setNotice("");
    setError("");
    setPanel("preview");
  }

  function showTests() {
    setTesting(true);
    setPanel("testing");
    setLearner(false);
  }

  const badgeState = published
    ? "published"
    : checked
      ? "checked"
      : yaml !== saved
        ? "dirty"
        : "draft";
  const statusTone =
    pending || loading ? "busy" : error ? "error" : published || checked || valid ? "ok" : "idle";
  const reportsList = reports.length > 0 && (
    <ul className="studio-reports">
      {reports.map((report) => (
        <li key={report.name}>
          <b data-pass={report.passed}>{report.passed ? "Passed" : "Failed"}</b>{" "}
          <span>
            {report.name}
            {!report.passed && report.error ? ` · ${report.error}` : ""}
          </span>
        </li>
      ))}
    </ul>
  );

  return (
    <main className="studio studio-python ui" data-tab={panel} data-learner={learner}>
      <AuthorHeader language="python" />
      {!denied && (
        <AuthorToolbar
          showSteps
          highlightCheck
          checking={pending === "check"}
          checked={!!checked || !!published}
          openTemplate={template && !pending ? openTemplate : undefined}
          saveDraft={yaml.trim() && !pending ? saveDraft : undefined}
          check={yaml.trim() && !pending && !published ? () => void run("check") : undefined}
          publish={checked && !pending && !published ? () => setConfirm(true) : undefined}
        />
      )}
      {denied ? (
        <div className="studio-denied">
          <p>Đăng nhập tài khoản tác giả để mở Studio.</p>
        </div>
      ) : (
        <div className="studio-body">
          <nav className="studio-mobile" aria-label="Khung làm việc Python">
            <button
              type="button"
              aria-pressed={panel === "editor"}
              onClick={() => {
                setPanel("editor");
                setLearner(false);
              }}
            >
              Soạn YAML
            </button>
            <button
              type="button"
              aria-pressed={panel === "preview"}
              onClick={() => setPanel("preview")}
            >
              Xem trước
            </button>
            <button type="button" aria-pressed={panel === "testing"} onClick={() => showTests()}>
              Kiểm thử
            </button>
          </nav>
          <div
            className="studio-work studio-python-work"
            ref={split}
            style={{ "--share": `${share}%` } as CSSProperties}
          >
            <section className="studio-preview">
              <div className="studio-panehead">
                <h2>{learner ? "Chế độ học viên" : "Thông tin đề và kiểm thử"}</h2>
                <button
                  type="button"
                  disabled={(!valid && !learner) || !!pending}
                  onClick={simulate}
                >
                  {learner ? "Về Studio" : "Thử làm bài"}
                </button>
              </div>
              <div className="studio-reader">
                {draft ? (
                  <>
                    <article className="studio-description">
                      <div className="studio-meta">
                        <span>{LEVELS[draft.difficulty] ?? draft.difficulty}</span>
                        {TOPICS_VI[draft.topic] ?? draft.topic} · {draft.minutes} phút
                      </div>
                      <h3>{draft.title}</h3>
                      {preview?.source !== yaml && (
                        <p className="studio-warning">Đang hiển thị bản hợp lệ gần nhất.</p>
                      )}
                      <p>{draft.description}</p>
                      <div className="studio-py-sig">
                        <code>{`def ${draft.function}(${draft.parameters.join(", ")}):`}</code>
                      </div>
                      <div className="studio-py-cases">
                        <table>
                          <thead>
                            <tr>
                              <th>Test</th>
                              <th>Args</th>
                              <th>Expected</th>
                            </tr>
                          </thead>
                          <tbody>
                            {draft.tests.map((test, idx) => (
                              <tr key={test.name}>
                                <td>
                                  {test.name}
                                  {idx >= 3 ? " (ẩn)" : ""}
                                </td>
                                <td>
                                  <code>{JSON.stringify(test.args)}</code>
                                </td>
                                <td>
                                  <code>{JSON.stringify(test.expected)}</code>
                                </td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                      {!learner && !testing && reportsList}
                    </article>
                    {learner && (
                      <div className="studio-learner-sql">
                        <h4>Code Python của bạn</h4>
                        <PythonEditor
                          label="Code Python học viên"
                          value={learnerCode}
                          onChange={(value) => {
                            setLearnerCode(value);
                            setReports([]);
                          }}
                          wrap
                        />
                        <div className="studio-tools">
                          <button
                            type="button"
                            disabled={!valid || !!pending}
                            onClick={() => void run("run")}
                          >
                            Nộp thử
                          </button>
                        </div>
                        {reportsList}
                      </div>
                    )}
                  </>
                ) : (
                  <div className="studio-empty" data-tone={error ? "error" : undefined}>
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
                        <path d="M8 7 3 12l5 5M16 7l5 5-5 5M13 5l-2 14" />
                      </svg>
                    </div>
                    <strong>
                      {loading
                        ? "Đang đọc YAML…"
                        : error
                          ? "YAML có lỗi cần sửa"
                          : "Bắt đầu soạn đề Python"}
                    </strong>
                    <p>
                      {loading
                        ? "Hệ thống đang kiểm tra cấu trúc và dựng bản xem trước."
                        : error
                          ? "Xem thông báo lỗi bên dưới để sửa trực tiếp trong trình soạn YAML."
                          : "Bấm Mở đề mẫu trên thanh công cụ, bấm Mở YAML hoặc kéo thả tệp .yaml vào khung bên phải."}
                    </p>
                    {!loading && !error && (
                      <div className="studio-schema-chips">
                        <code>id · title · function</code>
                        <code>starter · solution</code>
                        <code>tests</code>
                      </div>
                    )}
                  </div>
                )}
              </div>
            </section>
            <input
              className="studio-divider"
              type="range"
              aria-label="Tỷ lệ chiều rộng khung xem trước"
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
              onDragOver={(event) => {
                if (event.dataTransfer.types.includes("Files")) event.preventDefault();
              }}
              onDropCapture={(event) => {
                const selected = event.dataTransfer.files[0];
                if (!selected) return;
                event.preventDefault();
                event.stopPropagation();
                void openYaml(selected);
              }}
            >
              <div className="studio-panehead studio-file">
                <h2 className="studio-filetab">
                  <span aria-hidden="true">YAML</span> <code>{name || "de-python.yaml"}</code>
                </h2>
                <div className="studio-file-tools">
                  <span className="studio-badge" data-state={badgeState}>
                    {published
                      ? "Đã xuất bản"
                      : checked
                        ? "Đã xác nhận"
                        : yaml !== saved
                          ? "Chưa lưu"
                          : "Bản nháp"}
                  </span>
                  <input
                    ref={file}
                    type="file"
                    hidden
                    accept=".yaml,.yml"
                    onChange={(event) => {
                      void openYaml(event.currentTarget.files?.[0]);
                      event.currentTarget.value = "";
                    }}
                  />
                  <button type="button" disabled={!!pending} onClick={() => file.current?.click()}>
                    Mở YAML
                  </button>
                </div>
              </div>
              <YamlEditor
                value={yaml}
                onEdit={edit}
                editor={editor}
                issues={[]}
                locked={!!pending}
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
                    const next = !testing;
                    setTesting(next);
                    setPanel(next ? "testing" : "editor");
                  }}
                >
                  <span aria-hidden="true">{testing ? "▾" : "▸"}</span> Thử lời giải
                </button>
                <small>Python · Sandbox</small>
              </div>
              {testing && (
                <div className="studio-testbody">
                  <PythonEditor
                    label="Lời giải Python"
                    value={code}
                    onChange={(value) => {
                      setCode(value);
                      setReports([]);
                    }}
                    wrap
                  />
                  <div className="studio-tools">
                    <button
                      type="button"
                      disabled={!valid || !!pending}
                      onClick={() => void run("run")}
                    >
                      Chạy tất cả kiểm thử
                    </button>
                    <button
                      type="button"
                      disabled={
                        !valid || !!pending || code.trim() === (draft?.solution.trim() ?? "")
                      }
                      onClick={() => void run("solution")}
                    >
                      Cập nhật YAML
                    </button>
                  </div>
                  {reportsList}
                </div>
              )}
            </section>
          )}
          {error && (
            <p className="studio-errors" role="alert">
              {error}
            </p>
          )}
        </div>
      )}
      <footer className="studio-statusbar">
        <output className="studio-status" data-tone={statusTone}>
          {pending === "open"
            ? "Đang mở YAML…"
            : pending === "check"
              ? "Đang chạy kiểm thử…"
              : pending === "run"
                ? "Đang chạy code…"
                : pending === "solution"
                  ? "Đang cập nhật…"
                  : pending === "save"
                    ? "Đang xuất bản…"
                    : loading
                      ? "Đang đọc YAML…"
                      : error
                        ? "Cần xử lý lỗi"
                        : notice || (valid ? "YAML hợp lệ" : "Chờ nội dung YAML")}
          {published && (
            <a href={hrefOf({ name: "practice", area: "interviews", item: published.id })}>
              Mở đề vừa xuất bản →
            </a>
          )}
        </output>
        <span className="studio-statusbar-hint">Kéo thả .yaml · Tab thụt dòng</span>
      </footer>
      <Dialog open={confirm} title="Xuất bản đề Python?" onClose={() => setConfirm(false)}>
        <p>{checked?.title} sẽ xuất hiện trong thư viện Python Interview.</p>
        <div className="studio-tools">
          <button type="button" onClick={() => setConfirm(false)}>
            Quay lại
          </button>
          <button
            type="button"
            className="primary"
            onClick={() => {
              setConfirm(false);
              void run("save");
            }}
          >
            Xác nhận xuất bản
          </button>
        </div>
      </Dialog>
    </main>
  );
}
