import { useMemo, useState } from "react";
import { ReadOnlyCodeEditor } from "../../ReadOnlyCodeEditor";
import { SampleRowsTable } from "../../content/ResultComparison";
import { SchemaCanvas, layout } from "../modeling/SchemaCanvas";
import { generateSqlDdl } from "../modeling/ddl";
import { columnOrigin } from "./columnOrigin";
import { MODELING_DESIGNS, sourceDiagram } from "./scenarioModelingDesign";
import { previewCanvasTables } from "./scenarioModelingLab";
import type { ScenarioModelDraft, ScenarioModelingLabSpec } from "./scenarioModelingLab";
import type { EndToEndScenario } from "./scenariosData";

export function ScenarioModelingPreview({
  scenario,
  spec,
  draft,
  lang,
  onClose,
  initialTab,
}: {
  onClose: () => void;
  initialTab: "source" | "model" | "ddl";
  scenario: EndToEndScenario;
  spec: ScenarioModelingLabSpec;
  draft: ScenarioModelDraft;
  lang: "vi" | "en";
}) {
  const vi = lang === "vi";
  const [tab, setTab] = useState<"mapping" | "source" | "model" | "ddl">(initialTab);
  const [sample, setSample] = useState(scenario.sourceTables[0].name);
  const tables = useMemo(() => previewCanvasTables(spec, draft), [spec, draft]);
  const source = useMemo(() => sourceDiagram(scenario.id, scenario.sourceTables), [scenario]);
  const graph = useMemo(() => {
    const placed = layout(tab === "source" ? source : tables, true);
    if (tab === "model" && placed[0]?.columns.some((col) => col.ref)) {
      // Keep the separate-grain fact in the left lane with the primary fact.
      const secondary = placed.find(
        (table) => table.name === MODELING_DESIGNS[scenario.id].otherFact.name,
      );
      if (secondary) {
        secondary.x = 0;
        secondary.y = 145 + placed[0].columns.length * 32;
      }
    }
    return placed;
  }, [tab, source, tables, scenario.id]);
  const graphKey = graph.map((table) => `${table.name}:${table.columns.length}`).join("|");
  const fact = tables[0];
  const raw = scenario.sourceTables.find((t) => t.name === sample) ?? scenario.sourceTables[0];
  const ddl = generateSqlDdl(tables.filter((t) => t.columns.length > 0));
  // Include generated keys and SCD fields as well as direct copies from master data.
  const fieldMappings =
    tab === "mapping"
      ? tables.flatMap((table) =>
          table.columns.map((col) => ({
            target: `${table.name}.${col.name}`,
            ...columnOrigin(scenario, draft, table.name, col.name, lang),
          })),
        )
      : [];
  const refs = fact.columns.filter((column) => column.ref);
  return (
    <aside className="sc-model-preview" aria-label={vi ? "Xem trước mô hình" : "Model preview"}>
      <header className="sc-preview-head">
        <div className="sc-preview-title">
          <h3>{vi ? "Mô hình dữ liệu" : "Data model"}</h3>
          <button type="button" className="btn btn-small" onClick={onClose}>
            {vi ? "Đóng" : "Close"}
          </button>
        </div>
        <fieldset className="sc-preview-tabs" aria-label={vi ? "Kiểu xem" : "Preview view"}>
          {(
            [
              ["mapping", "Mapping"],
              ["source", vi ? "ERD nguồn" : "Source ERD"],
              ["model", vi ? "ERD đích" : "Target ERD"],
              ["ddl", "SQL DDL"],
            ] as const
          ).map(([id, label]) => (
            <button type="button" key={id} aria-pressed={tab === id} onClick={() => setTab(id)}>
              {label}
            </button>
          ))}
        </fieldset>
      </header>
      <div className="sc-preview-body">
        {tab === "mapping" &&
          (fieldMappings.length === 0 ? (
            <p className="sc-model-note">
              {vi
                ? "Cột nguồn đã chọn sẽ xuất hiện ở đây cùng cột đích."
                : "Selected source fields and their target columns appear here."}
            </p>
          ) : (
            <>
              <table className="sc-lineage">
                <thead>
                  <tr>
                    <th>{vi ? "Nguồn hoặc biểu thức" : "Source or expression"}</th>
                    <th>{vi ? "Cột đích" : "Target column"}</th>
                    <th>{vi ? "Vai trò" : "Role"}</th>
                  </tr>
                </thead>
                <tbody>
                  {fieldMappings.map(({ source, target, role, explanation }) => (
                    <tr key={target}>
                      <td>
                        <code>{source}</code>
                      </td>
                      <td>
                        <code>{target}</code>
                      </td>
                      <td>
                        <details>
                          <summary>{role}</summary>
                          {explanation}
                        </details>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
              {refs.length > 0 && (
                <div className="sc-preview-links">
                  <h4>{vi ? "Khóa ngoại của fact" : "Fact foreign keys"}</h4>
                  {refs.map((col) => (
                    <p key={col.name}>
                      <code>{col.name}</code> → <code>{col.ref}</code>
                    </p>
                  ))}
                </div>
              )}
            </>
          ))}
        {(tab === "source" || tab === "model") && (
          <div className="sc-preview-graph">
            <SchemaCanvas key={`${tab}:${graphKey}`} tables={graph} readOnly fitOnMeasure />
          </div>
        )}
        {tab === "source" && (
          <div className="sc-preview-sample">
            <label>
              {vi ? "Dữ liệu mẫu" : "Sample data"}
              <select value={raw.name} onChange={(e) => setSample(e.target.value)}>
                {scenario.sourceTables.map((table) => (
                  <option key={table.name}>{table.name}</option>
                ))}
              </select>
            </label>
            <SampleRowsTable title={raw.name} columns={raw.columns} rows={raw.rows} />
          </div>
        )}
        {tab === "ddl" && <ReadOnlyCodeEditor code={ddl} language="sql" />}
      </div>
    </aside>
  );
}
