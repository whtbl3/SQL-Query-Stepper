import { useState } from "react";
import { decisionView } from "./designFlow";
import { rememberActiveScenario } from "./scenarioContext";
import type { EndToEndScenario } from "./scenariosData";

type Base = { scenario: EndToEndScenario; lang: "vi" | "en" };
const icons = [
  "M4 6a8 3 0 1 0 16 0 8 3 0 1 0 -16 0M4 6v12a8 3 0 0 0 16 0V6M4 12a8 3 0 0 0 16 0",
  "M3 12h5l3-8 4 16 3-8h3",
  "M3 6l9-4 9 4-9 4z M3 12l9 4 9-4M3 18l9 4 9-4",
  "M4 7h16l-4-4M20 17H4l4 4M20 7l-4 4M4 17l4-4",
  "M12 3l8 3v6q0 5-8 9-8-4-8-9V6zM8 12l3 3 5-6",
  "M3 12a9 9 0 1 0 2-6L3 8M3 3v5h5M12 7v5l3 2",
  "M3 4h18v16H3zM3 9h18M10 9v11M3 14h18",
  "M3 4h7v6H3zM14 14h7v6h-7zM10 7h7v7M14 17H7v-7",
  "M4 6h16M4 12h16M4 18h16M8 3v6M16 9v6M8 15v6",
];
export function DiagramIcon({ index }: { index: number }) {
  return (
    <svg
      width="18"
      height="18"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.7"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d={icons[index]} />
    </svg>
  );
}
export function SampleBrowser({ scenario, lang, initial = 0 }: Base & { initial?: number }) {
  const [selected, setSelected] = useState(initial);
  const table = scenario.sourceTables[selected];
  return (
    <section className="flow-data">
      <div className="flow-files">
        {scenario.sourceTables.map((t, i) => (
          <button
            type="button"
            key={t.name}
            aria-pressed={i === selected}
            onClick={() => setSelected(i)}
          >
            <DiagramIcon index={6} />
            {t.name}
          </button>
        ))}
      </div>
      <p>{table.role[lang]}</p>
      <div className="flow-rows">
        <table aria-label={table.name}>
          <thead>
            <tr>
              {table.columns.map((c) => (
                <th key={c}>{c}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {table.rows.map((row, i) => (
              <tr key={`${row[0]}-${i}`}>
                {row.map((v, j) => (
                  <td key={table.columns[j]} data-empty={v == null}>
                    {String(v ?? "NULL")}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
export function BusinessBrief({ scenario, lang }: Base) {
  return (
    <div className="flow-brief">
      <h2>{scenario.title[lang]}</h2>
      <p>{scenario.requirement.context[lang]}</p>
      <dl>
        {scenario.requirement.metrics.map((m) => (
          <div key={m.value}>
            <dt>{m.label[lang]}</dt>
            <dd>{m.value}</dd>
          </div>
        ))}
      </dl>
    </div>
  );
}

export function DesignCanvas({
  scenario,
  lang,
  at,
  picks,
  select,
  graded,
}: Base & {
  at: number;
  picks: (number | null)[];
  select: (index: number) => void;
  graded: boolean;
}) {
  const vi = lang === "vi";
  const [table, setTable] = useState<number | null>(null);
  const active = decisionView(scenario, at);
  const answer = picks[at];
  const effect = answer == null ? null : scenario.designDecisions[at].options[answer].why[lang];
  return (
    <div className="flow-design">
      <div className="flow-tools">
        <button type="button" aria-pressed={table === null} onClick={() => setTable(null)}>
          <DiagramIcon index={7} />
          {vi ? "Kiến trúc" : "Architecture"}
        </button>
        <button type="button" aria-pressed={table !== null} onClick={() => setTable(active.table)}>
          <DiagramIcon index={6} />
          {vi ? "Dữ liệu nguồn" : "Source data"}
        </button>
        {scenario.deepDesignLink && (
          <a
            href={scenario.deepDesignLink.href}
            onClick={() => rememberActiveScenario(scenario.id)}
          >
            {vi ? "Bài mở rộng" : "Deep dive"} ↗
          </a>
        )}
      </div>
      {table !== null ? (
        <SampleBrowser scenario={scenario} lang={lang} initial={table} />
      ) : (
        <div className="flow-work">
          <BusinessBrief scenario={scenario} lang={lang} />
          <div className="flow-net">
            <div
              className="flow-network"
              role="tablist"
              aria-label={vi ? "Quyết định" : "Decisions"}
            >
              <button type="button" className="flow-source" onClick={() => setTable(0)}>
                <DiagramIcon index={0} />
                <strong>{vi ? "Dữ liệu nguồn" : "Source data"}</strong>
                <span>
                  {scenario.sourceTables.length} {vi ? "bảng nguồn" : "source tables"} ↗
                </span>
              </button>
              {scenario.designDecisions.map((d, i) => {
                const view = decisionView(scenario, i);
                const pick = picks[i];
                return (
                  <button
                    type="button"
                    key={d.id}
                    role="tab"
                    aria-selected={at === i}
                    className="flow-decision"
                    data-status={
                      pick == null ? "empty" : graded && pick !== d.correct ? "miss" : "chosen"
                    }
                    onClick={() => select(i)}
                  >
                    <DiagramIcon index={i + 1} />
                    <small>{pick == null ? i + 1 : graded && pick !== d.correct ? "!" : "✓"}</small>
                    <strong>{view.title[lang]}</strong>
                    <span>
                      {pick == null
                        ? vi
                          ? "Chọn phương án"
                          : "Choose an option"
                        : view.choices[pick][lang]}
                    </span>
                  </button>
                );
              })}
            </div>
          </div>
          <div className="flow-evidence">
            <div>
              <DiagramIcon index={7} />
              <strong>
                {effect && !graded
                  ? vi
                    ? "Kết quả của lựa chọn"
                    : "Effect of this choice"
                  : vi
                    ? "Ảnh hưởng đến mô hình"
                    : "Impact on the model"}
              </strong>
              <button type="button" onClick={() => setTable(active.table)}>
                {scenario.sourceTables[active.table].name} ↗
              </button>
            </div>
            <p aria-live="polite">
              {effect && !graded ? effect.replaceAll("`", "") : active.impact[lang]}
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
