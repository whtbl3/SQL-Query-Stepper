import { useContentLang } from "../../content/lang";
import type { Route } from "../router";
import { useCatalog } from "../system/content";
import { useUnifiedProgress } from "../unifiedProgress";
import {
  matchScenarioStep,
  readActiveScenario,
  rememberActiveScenario,
  rememberScenarioStage,
} from "./scenarioContext";
import "./scenario-ribbon.css";

/** Compact Full-Loop navigation bar shown at the top of child workspaces (Design Case,
 *  Data Modeling, SQL/PySpark) when accessed as part of an End-to-End Scenario. */
export function ScenarioRibbon({ route }: { route: Route }) {
  const [lang] = useContentLang();
  const activeId = readActiveScenario();
  const match = matchScenarioStep(route, activeId);
  const { catalog } = useCatalog();
  const { isDone } = useUnifiedProgress(catalog?.solved);

  if (!match) return null;

  const done = isDone(match.taskKind, match.taskId);

  return (
    <section className="sc-ribbon ui" aria-label="Full-Loop scenario navigation">
      <div className="sc-ribbon-left">
        <span className="sc-ribbon-badge">FULL-LOOP</span>
        <strong className="sc-ribbon-company">{match.scenario.company}</strong>
        <span className="sc-ribbon-sep" aria-hidden="true">
          ·
        </span>
        <span className="sc-ribbon-stage">{match.stageLabel[lang]}</span>
        {done && (
          <span className="sc-ribbon-done">{lang === "vi" ? "✓ Đã đạt" : "✓ Completed"}</span>
        )}
      </div>
      <div className="sc-ribbon-actions">
        <a
          className="sc-ribbon-back"
          href={match.backHref}
          onClick={() => rememberScenarioStage(match.scenario.id, match.backStage)}
        >
          ← {lang === "vi" ? `Về ${match.scenario.company}` : `Back to ${match.scenario.company}`}
        </a>
        <a
          className={`sc-ribbon-next${done ? " is-ready" : ""}`}
          href={match.nextHref}
          onClick={() => {
            rememberActiveScenario(match.scenario.id);
            if (match.nextStage) rememberScenarioStage(match.scenario.id, match.nextStage);
          }}
        >
          {match.nextLabel[lang]}
        </a>
      </div>
    </section>
  );
}
