import { PythonCode } from "../PythonCode";
import { SqlCode } from "../SqlCode";
import { useUnifiedProgress } from "../unifiedProgress";
import copy from "./interview-qa.vi.json";
import { exerciseLink } from "./reportDestinations";
import type questions from "./reported-prompts.json";
import "./interview-reports.css";

export function ReportAnswer({ question: q }: { question: (typeof questions)[number] }) {
  const practice = exerciseLink(q.id);
  const { isDone, toggle } = useUnifiedProgress();
  const reviewed = isDone("qa", q.id);
  return (
    <article id={q.id} className="qa-answer" aria-label={copy.answer}>
      <div className="qa-answer-rail">
        <h2>{copy.answer}</h2>
        <div className="qa-answer-actions">
          <button
            type="button"
            className={`btn btn-small qa-review-btn${reviewed ? " is-done" : ""}`}
            aria-pressed={reviewed}
            onClick={() => toggle("qa", q.id)}
          >
            {reviewed ? "✓ Đã nắm" : "Đánh dấu đã nắm"}
          </button>
          {practice && (
            <a className="btn btn-small qa-practice" href={practice.href}>
              {practice.label}
            </a>
          )}
        </div>
      </div>
      <div className="qa-answer-main">
        {q.answer.map((p) => (
          <p key={p}>{p}</p>
        ))}
        {q.example &&
          (q.example.language === "sql" ? (
            <SqlCode code={q.example.code} />
          ) : (
            <PythonCode code={q.example.code} />
          ))}
      </div>
      <footer>
        {copy.attribution} · {q.role} · {copy.source} {q.sourceRef}
        {q.documentation && (
          <>
            {" "}
            · <a href={q.documentation}>{copy.documentation}</a>
          </>
        )}
      </footer>
    </article>
  );
}
