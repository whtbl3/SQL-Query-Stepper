import { Coded } from "../../content/Instructions";
import { useContentLang } from "../../content/lang";

/** The structured brief of a problem: the task in a sentence or two, every output column with
 *  how it is computed, then the rules (filters, rounding, ties, row order). */
export interface BriefText {
  goal: string[];
  returns: [string, string][];
  rules: string[];
}
export type Brief = Partial<Record<"vi" | "en", BriefText>>;

const COPY = {
  en: {
    task: "Task",
    returns: "Return these columns",
    column: "Column",
    meaning: "What it holds",
    rules: "Rules",
  },
  vi: {
    task: "Đề bài",
    returns: "Các cột cần trả về",
    column: "Cột",
    meaning: "Ý nghĩa",
    rules: "Quy tắc",
  },
};

/** The brief in the language the learner reads content in (VI|EN, shared with lessons). A
 *  problem without a Vietnamese brief stays English and shows no switch. */
export function BriefView({ brief: both }: { brief: Brief }) {
  const [chosen, setLang] = useContentLang();
  const hasVi = Boolean(both.vi && both.en);
  const lang = hasVi ? chosen : "en";
  const brief = both[lang] ?? both.en ?? both.vi;
  if (!brief) return null;
  const copy = COPY[lang];
  return (
    <div className="exercise-instructions iv-brief" lang={lang}>
      {hasVi && (
        <fieldset className="iv-brief-lang">
          <legend className="visually-hidden">Language of the brief</legend>
          {(["vi", "en"] as const).map((id) => (
            <button key={id} type="button" aria-pressed={lang === id} onClick={() => setLang(id)}>
              {id.toUpperCase()}
            </button>
          ))}
        </fieldset>
      )}
      <div>
        <strong className="exercise-label">{copy.task}:</strong>
        {brief.goal.map((line) => (
          <p key={line}>
            <Coded text={line} />
          </p>
        ))}
      </div>
      <div>
        <strong className="exercise-label">{copy.returns}:</strong>
        <div className="iv-brief-returns">
          <table>
            <thead>
              <tr>
                <th scope="col">{copy.column}</th>
                <th scope="col">{copy.meaning}</th>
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
          <strong className="exercise-label">{copy.rules}:</strong>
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
