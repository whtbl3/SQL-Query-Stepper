import { useContentLang } from "../../content/lang";
import { parseRoute } from "../router";
import {
  type LoopStepContext,
  matchScenarioStep,
  readActiveScenario,
  rememberActiveScenario,
  rememberScenarioStage,
} from "./scenarioContext";
import "./scenario-ribbon.css";

/** Resolves whether the current URL is inside an End-to-End Scenario child workspace. */
export function useScenarioLoop(): LoopStepContext | null {
  if (typeof window === "undefined") return null;
  const route = parseRoute(window.location.hash, window.location.pathname);
  return matchScenarioStep(route, readActiveScenario());
}

/** Inline Return + Next-Stage links merged directly into a workspace's single top header bar. */
export function ScenarioHeaderLinks({
  match,
  variant = "btn",
}: {
  match: LoopStepContext;
  variant?: "btn" | "sys";
}) {
  const [lang] = useContentLang();
  const backCls = variant === "sys" ? "sx-ws-back" : "btn btn-quiet btn-small";
  const nextCls = variant === "sys" ? "sx-ws-back" : "btn btn-primary btn-small";
  return (
    <>
      <a
        className={backCls}
        href={match.backHref}
        onClick={() => rememberScenarioStage(match.scenario.id, match.backStage)}
      >
        ← {match.scenario.company}
      </a>
      <a
        className={nextCls}
        href={match.nextHref}
        onClick={() => {
          rememberActiveScenario(match.scenario.id);
          if (match.nextStage) rememberScenarioStage(match.scenario.id, match.nextStage);
        }}
      >
        {match.nextLabel[lang]}
      </a>
    </>
  );
}
