import { Coded } from "../../content/Instructions";

/** The structured brief of a problem: the task in a sentence or two, every output column with
 *  how it is computed, then the rules (filters, rounding, ties, row order). */
export interface BriefText {
  goal: string[];
  returns: [string, string][];
  rules: string[];
}
export type Brief = Partial<Record<"vi" | "en", BriefText>>;

const COPY = {
  task: "Task",
  returns: "Return these columns",
  column: "Column",
  meaning: "What it holds",
  rules: "Rules",
};

export function BriefView({ brief }: { brief: BriefText }) {
  return (
    <div className="exercise-instructions iv-brief">
      <div>
        <strong className="exercise-label">{COPY.task}:</strong>
        {brief.goal.map((line) => (
          <p key={line}>
            <Coded text={line} />
          </p>
        ))}
      </div>
      <div>
        <strong className="exercise-label">{COPY.returns}:</strong>
        <div className="iv-brief-returns">
          <table>
            <thead>
              <tr>
                <th scope="col">{COPY.column}</th>
                <th scope="col">{COPY.meaning}</th>
              </tr>
            </thead>
            <tbody>
              {brief.returns.map(([column, meaning]) => (
                <tr key={column}>
                  <td>
                    <code>{column}</code>
                  </td>
                  <td>
                    <Coded text={meaning} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
      {brief.rules.length > 0 && (
        <div>
          <strong className="exercise-label">{COPY.rules}:</strong>
          <ul className="iv-brief-rules">
            {brief.rules.map((rule) => (
              <li key={rule}>
                <Coded text={rule} />
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
