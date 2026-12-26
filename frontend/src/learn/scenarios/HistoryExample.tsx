import { useState } from "react";
import { MODELING_DESIGNS } from "./scenarioModelingDesign";
import type { HistoryPolicy, ModelDimensionDraft } from "./scenarioModelingLab";
import type { EndToEndScenario } from "./scenariosData";
import "./historyExample.css";

// The same master records used by the lab's history checks. Dates and version
// keys in the simulation illustrate a change after the source snapshot.
const EXAMPLES: Record<string, { id: number; nameColumn: string }> = {
  "sf-products": { id: 11, nameColumn: "product_name" },
  "sf-customers": { id: 1, nameColumn: "name" },
  "cw-pages": { id: 4, nameColumn: "url" },
  "vr-drivers": { id: 2, nameColumn: "name" },
};

export function HistoryExample({
  scenario,
  lang,
  feedId,
  policy,
  dimension,
}: {
  scenario: EndToEndScenario;
  lang: "vi" | "en";
  feedId: string;
  policy: HistoryPolicy | undefined;
  dimension?: Pick<ModelDimensionDraft, "name" | "useSurrogateKey">;
}) {
  const [after, setAfter] = useState(false);
  const vi = lang === "vi";
  const design = MODELING_DESIGNS[scenario.id];
  const feed = design.dimensions[feedId];
  const example = EXAMPLES[feedId];
  const change = feed?.change;
  if (!change || !example) return null;

  const source = scenario.sourceTables.find((t) => t.name === feed.source);
  const sourceKey = design.sourceKeys[feed.source];
  const record = source?.rows.find((r) => r[source.columns.indexOf(sourceKey)] === example.id);
  const label = source && record?.[source.columns.indexOf(example.nameColumn)];
  const businessKey = feedId === "vr-drivers" ? "driver_id" : sourceKey;
  const base =
    dimension?.name.trim().replace(/^dim_/, "").replace(/s$/, "") ||
    businessKey.replace(/_id$/, "");
  const versioned = policy === "scd2";
  const usesSurrogate = versioned || dimension?.useSurrogateKey !== false;
  const key = usesSurrogate ? `${base}_sk` : businessKey;
  const [start, prior, effective] =
    feedId === "cw-pages"
      ? vi
        ? ["01/03", "01/03", "15/04"]
        : ["Mar 1", "Mar 1", "Apr 15"]
      : vi
        ? ["01/01", "10/01", "15/02"]
        : ["Jan 1", "Jan 10", "Feb 15"];
  const rows = versioned
    ? [
        { key: 41, value: change.before, from: start, to: effective },
        { key: 42, value: change.after, from: effective, to: "∞" },
      ]
    : [
        {
          key: usesSurrogate ? 41 : example.id,
          value: policy === "scd1" ? change.after : change.before,
        },
      ];
  // The effective date belongs to the new interval [valid_from, valid_to).
  const match = rows[after && versioned ? 1 : 0];
  const expected = after ? change.after : change.before;

  return (
    <div className="sc-history-example">
      <div className="sc-history-source">
        <strong>{label}</strong>
        <code>
          {businessKey} = {example.id}
        </code>
      </div>
      <div className="sc-history-source">
        <span>
          {vi ? "Mô phỏng" : "Example"} · {effective}
        </span>
        <span>
          {change.before} → <strong>{change.after}</strong>
        </span>
      </div>
      {policy && (
        <>
          <table
            aria-label={vi ? "Các dòng dimension sau thay đổi" : "Dimension rows after the change"}
          >
            <thead>
              <tr>
                <th>{key}</th>
                <th>{change.column}</th>
                {versioned && (
                  <>
                    <th>valid_from</th>
                    <th>valid_to</th>
                  </>
                )}
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.key} data-match={row === match}>
                  <td>{row.key}</td>
                  <td>{row.value}</td>
                  {"from" in row && (
                    <>
                      <td>{row.from}</td>
                      <td>{row.to}</td>
                    </>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
          <fieldset
            className="sc-history-dates"
            aria-label={vi ? "Ngày phát sinh fact" : "Fact event date"}
          >
            <span>{vi ? "Tra fact ngày" : "Look up fact on"}</span>
            <button type="button" aria-pressed={!after} onClick={() => setAfter(false)}>
              {prior}
            </button>
            <button type="button" aria-pressed={after} onClick={() => setAfter(true)}>
              {effective}
            </button>
          </fieldset>
          <output className="sc-history-lookup">
            <code>
              fact.{key} = {match.key}
            </code>{" "}
            → <strong>{match.value}</strong>
            {expected !== match.value && (
              <span>
                {vi ? "Tại thời điểm đó, giá trị đúng là" : "The value at event time was"}{" "}
                {expected}.
              </span>
            )}
          </output>
        </>
      )}
    </div>
  );
}
