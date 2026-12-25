import type { EditorView } from "@codemirror/view";
import { type CSSProperties, useEffect, useRef, useState } from "react";
import { Dialog } from "../../Dialog";
import { TOPICS_VI } from "../interviews/topicsVi";
import { hrefOf } from "../router";
import { AuthorHeader } from "./AuthorHeader";
import { AuthorToolbar } from "./AuthorWorkflow";
import { YamlEditor } from "./YamlEditor";
import "../code-surface.css";
import "./AuthorSql.css";

const DRAFT_KEY = "chalkline.author.python.yaml";

type TestReport = { name: string; passed: boolean };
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

async function request<T>(endpoint: string, yaml?: string, signal?: AbortSignal): Promise<T> {
  const response = await fetch(`/api/authoring/python/${endpoint}`, {
    method: yaml === undefined ? "GET" : "POST",
    headers: yaml === undefined ? undefined : { "Content-Type": "application/json" },
    body: yaml === undefined ? undefined : JSON.stringify({ yaml }),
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
  const [panel, setPanel] = useState<"editor" | "preview">("editor");
  const [checked, setChecked] = useState<Checked | null>(null);
  const [published, setPublished] = useState<Published | null>(null);
  const [reports, setReports] = useState<TestReport[]>([]);
  const [notice, setNotice] = useState("");
  const [error, setError] = useState("");
  const [denied, setDenied] = useState(false);
  const [pending, setPending] = useState<"check" | "save" | "open" | null>(null);
  const [confirm, setConfirm] = useState(false);
  const [share, setShare] = useState(38);
  const editor = useRef<EditorView | null>(null);
  const file = useRef<HTMLInputElement>(null);
  const split = useRef<HTMLDivElement>(null);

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

  function edit(value: string) {
    setYaml(value);
    setChecked(null);
    setPublished(null);
    setReports([]);
    setNotice("");
    setError("");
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
      setPanel("editor");
    } catch {
      setError("Không đọc được tệp YAML.");
    } finally {
      setPending(null);
    }
  }

  async function run(action: "check" | "save") {
    if (pending || published || !yaml.trim() || (action === "save" && !checked)) return;
    setPending(action);
    setError("");
    setNotice("");
    setPanel("preview");
    try {
      if (action === "check") {
        setChecked(null);
        setReports([]);
        const result = await request<Checked>("check", yaml);
        setChecked(result);
        setReports(result.tests);
        setNotice("Lời giải đã qua tất cả bộ kiểm thử.");
      } else {
        const result = await request<Published>("save", yaml);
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
    setPanel("editor");
    editor.current?.focus();
  }

  const badgeState = published
    ? "published"
    : checked
      ? "checked"
      : yaml !== saved
        ? "dirty"
        : "draft";
  const statusTone = pending ? "busy" : error ? "error" : published || checked ? "ok" : "idle";

  return (
    <main className="studio studio-python ui" data-tab={panel}>
      <AuthorHeader language="python" />
      {!denied && (
        <AuthorToolbar
          showSteps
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
          <div className="studio-mobile">
            <button
              type="button"
              aria-pressed={panel === "editor"}
              onClick={() => setPanel("editor")}
            >
              Soạn YAML
            </button>
            <button
              type="button"
              aria-pressed={panel === "preview"}
              onClick={() => setPanel("preview")}
            >
              Kết quả
            </button>
          </div>
          <div
            className="studio-work studio-python-work"
            ref={split}
            style={{ "--share": `${share}%` } as CSSProperties}
          >
            <section className="studio-preview">
              <div className="studio-panehead">
                <h2>Thông tin đề và kiểm thử</h2>
              </div>
              <div className="studio-reader">
                {checked ? (
                  <>
                    <h3>{checked.title}</h3>
                    <p>{TOPICS_VI[checked.topic] ?? checked.topic}</p>
                    <p>{checked.description}</p>
                  </>
                ) : (
                  <div className="studio-empty">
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
                    <strong>Bắt đầu soạn đề Python</strong>
                    <p>
                      Mở đề mẫu hoặc nhập YAML. Ba test đầu hiển thị cho học viên, các test còn lại
                      dùng khi chấm bài.
                    </p>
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
                      <code>id · title · entry</code>
                      <code>starter · solution</code>
                      <code>tests</code>
                    </div>
                  </div>
                )}
                {!!reports.length && (
                  <ul className="studio-reports">
                    {reports.map((report) => (
                      <li key={report.name}>
                        <b data-pass={report.passed}>{report.passed ? "Passed" : "Failed"}</b>{" "}
                        {report.name}
                      </li>
                    ))}
                  </ul>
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
              {template && !yaml.trim() && (
                <details className="studio-example" open>
                  <summary>Gợi ý mẫu</summary>
                  <p>Xem cách khai báo hàm, đối số và kết quả mong đợi cho từng test.</p>
                  <button type="button" disabled={!!pending} onClick={openTemplate}>
                    Mở đề YAML mẫu
                  </button>
                </details>
              )}
              <YamlEditor
                value={yaml}
                onEdit={edit}
                editor={editor}
                issues={[]}
                locked={!!pending}
              />
            </section>
          </div>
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
              : pending === "save"
                ? "Đang xuất bản…"
                : error
                  ? "Cần xử lý lỗi"
                  : notice || "Chờ nội dung YAML"}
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
