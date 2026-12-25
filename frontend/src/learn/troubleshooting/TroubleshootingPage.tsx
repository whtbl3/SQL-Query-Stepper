import { useState } from "react";
import { useContentLang } from "../../content/lang";
import { PageActions } from "../PageActions";
import { useCatalog } from "../system/content";
import { useUnifiedProgress } from "../unifiedProgress";
import {
  INCIDENT_CATEGORIES,
  INCIDENT_DRILLS,
  type IncidentCategory,
  type IncidentDrill,
  LINKED_SYS_DRILLS,
} from "./troubleshootingData";
import "./troubleshooting.css";

export default function TroubleshootingPage() {
  const [lang] = useContentLang();
  const { catalog } = useCatalog();
  const { isDone, mark } = useUnifiedProgress(catalog?.solved);
  const [category, setCategory] = useState<IncidentCategory | "all">("all");
  const [openDrill, setOpenDrill] = useState<string>(INCIDENT_DRILLS[0].id);

  const visibleDrills = INCIDENT_DRILLS.filter(
    (d) => category === "all" || d.category === category,
  );
  const visibleLinked = LINKED_SYS_DRILLS.filter(
    (q) => category === "all" || q.category === category,
  );

  const totalCount = INCIDENT_DRILLS.length + LINKED_SYS_DRILLS.length;
  const solvedCount =
    INCIDENT_DRILLS.filter((d) => isDone("troubleshooting", d.id)).length +
    LINKED_SYS_DRILLS.filter((q) => isDone("system", q.id)).length;

  return (
    <main className="ui page tr-page">
      <header className="tr-top">
        <div className="tr-title-wrap">
          <p className="tr-eyebrow">Practice / Troubleshooting</p>
          <h1>{lang === "vi" ? "Troubleshooting thực chiến" : "Production Troubleshooting"}</h1>
          <p className="tr-lead">
            {lang === "vi"
              ? "Đọc log, chỉ số cluster và chẩn đoán sự cố Data Engineering kinh điển: Spark OOM, Data Skew, Kafka Lag, Small Files và dữ liệu trùng lặp."
              : "Read logs, inspect cluster metrics, and diagnose classic Data Engineering incidents: Spark OOM, Data Skew, Kafka Lag, Small Files, and duplicate data."}
          </p>
        </div>
        <PageActions />
      </header>

      <div className="tr-bar">
        <fieldset className="tr-filters">
          <legend className="visually-hidden">
            {lang === "vi" ? "Lọc theo loại sự cố" : "Filter by incident category"}
          </legend>
          {INCIDENT_CATEGORIES.map((cat) => (
            <button
              key={cat.id}
              type="button"
              aria-pressed={category === cat.id}
              onClick={() => setCategory(cat.id)}
            >
              {cat.label[lang]}
            </button>
          ))}
        </fieldset>
        <div className="tr-progress">
          <span className="tr-progress-track" aria-hidden="true">
            <span style={{ width: `${totalCount ? (100 * solvedCount) / totalCount : 0}%` }} />
          </span>
          <strong>
            {solvedCount}/{totalCount}
          </strong>{" "}
          {lang === "vi" ? "đã xử lý" : "resolved"}
        </div>
      </div>

      <section className="tr-section" aria-label="Incident war-room drills">
        <div className="tr-section-head">
          <h2>
            {lang === "vi" ? "Tình huống sự cố (War-Room Drills)" : "Incident War-Room Drills"}
          </h2>
          <span>{visibleDrills.length}</span>
        </div>
        <div className="tr-drill-list">
          {visibleDrills.map((drill) => (
            <DrillCard
              key={drill.id}
              drill={drill}
              lang={lang}
              open={openDrill === drill.id}
              solved={isDone("troubleshooting", drill.id)}
              onToggle={() => setOpenDrill(openDrill === drill.id ? "" : drill.id)}
              onSolved={() => mark("troubleshooting", drill.id)}
            />
          ))}
        </div>
      </section>

      <section className="tr-section" aria-label="Deep-dive system troubleshooting questions">
        <div className="tr-section-head">
          <h2>
            {lang === "vi"
              ? "Bài tập chẩn đoán chuyên sâu (chấm trên server)"
              : "Deep-Dive Diagnostic Questions (server-graded)"}
          </h2>
          <span>{visibleLinked.length}</span>
        </div>
        <ul className="tr-linked-list">
          {visibleLinked.map((item) => {
            const done = isDone("system", item.id);
            return (
              <li key={item.id} className={done ? "is-done" : undefined}>
                <a href={item.href}>
                  <span className="tr-check" aria-hidden="true">
                    {done ? "✓" : ""}
                  </span>
                  <span className="tr-linked-title">{item.title[lang]}</span>
                  <span className="tr-level">{item.level}</span>
                  <span className="tr-go" aria-hidden="true">
                    {lang === "vi" ? "Luyện ›" : "Practice ›"}
                  </span>
                </a>
              </li>
            );
          })}
        </ul>
      </section>
    </main>
  );
}

function DrillCard({
  drill,
  lang,
  open,
  solved,
  onToggle,
  onSolved,
}: {
  drill: IncidentDrill;
  lang: "vi" | "en";
  open: boolean;
  solved: boolean;
  onToggle: () => void;
  onSolved: () => void;
}) {
  const [picked, setPicked] = useState<number | null>(null);
  const [checked, setChecked] = useState(false);
  const isCorrect = checked && picked === drill.correct;

  const submit = () => {
    if (picked === null) return;
    setChecked(true);
    if (picked === drill.correct) onSolved();
  };

  return (
    <article className={`tr-drill${open ? " is-open" : ""}${solved ? " is-solved" : ""}`}>
      <button type="button" className="tr-drill-head" aria-expanded={open} onClick={onToggle}>
        <span className={`tr-sev tr-sev--${drill.severity.toLowerCase()}`}>{drill.severity}</span>
        <span className="tr-drill-title">
          <strong>{drill.title[lang]}</strong>
          <small>{drill.level}</small>
        </span>
        {solved && (
          <span className="tr-solved-pill">{lang === "vi" ? "✓ Đã xử lý" : "✓ Resolved"}</span>
        )}
        <span className="tr-chevron" aria-hidden="true">
          {open ? "⌄" : "›"}
        </span>
      </button>

      {open && (
        <div className="tr-drill-body">
          <div className="tr-symptoms">
            <h3>{lang === "vi" ? "Triệu chứng ghi nhận" : "Observed Symptoms"}</h3>
            <ul>
              {drill.symptoms[lang].map((line) => (
                <li key={line}>{line}</li>
              ))}
            </ul>
            <pre className="tr-log">
              <code>{drill.snippet}</code>
            </pre>
          </div>

          <div className="tr-quiz">
            <h3>{drill.question[lang]}</h3>
            <div className="tr-options">
              {drill.options.map((opt, idx) => {
                const chosen = picked === idx;
                const state = checked
                  ? idx === drill.correct
                    ? "is-right"
                    : chosen
                      ? "is-wrong"
                      : ""
                  : chosen
                    ? "is-picked"
                    : "";
                return (
                  <button
                    key={opt.en}
                    type="button"
                    className={`tr-opt ${state}`}
                    onClick={() => {
                      setPicked(idx);
                      setChecked(false);
                    }}
                  >
                    <span className="tr-opt-letter">{String.fromCharCode(65 + idx)}</span>
                    <span>{opt[lang]}</span>
                  </button>
                );
              })}
            </div>

            <div className="tr-actions">
              <button
                type="button"
                className="btn btn-primary btn-small"
                disabled={picked === null}
                onClick={submit}
              >
                {lang === "vi" ? "Kiểm tra chẩn đoán" : "Check diagnosis"}
              </button>
              <a className="btn btn-quiet btn-small" href={drill.relatedHref}>
                {drill.relatedLabel[lang]} →
              </a>
            </div>

            {checked && (
              <div className={`tr-verdict ${isCorrect ? "is-right" : "is-wrong"}`}>
                <p className="tr-verdict-title">
                  {isCorrect
                    ? lang === "vi"
                      ? "Chính xác — đúng nguyên nhân gốc và hướng xử lý."
                      : "Correct — right root cause and remediation."
                    : lang === "vi"
                      ? "Chưa đúng — xem lại phân tích nguyên nhân gốc bên dưới."
                      : "Not quite — review the root-cause breakdown below."}
                </p>
                <p>{drill.explanation[lang]}</p>
                <h4>
                  {lang === "vi" ? "Checklist xử lý trên production" : "Production Fix Checklist"}
                </h4>
                <ul>
                  {drill.checklist[lang].map((step) => (
                    <li key={step}>{step}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </div>
      )}
    </article>
  );
}
