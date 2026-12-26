import { type Route, hrefOf } from "../router";
import type { UnifiedKind } from "../unifiedProgress";
import { END_TO_END_SCENARIOS, type EndToEndScenario } from "./scenariosData";

export type ScenarioStageId = "design" | "modeling" | "coding" | "qa";

export const DESIGN_STORAGE_KEY = "chalkline.scenarioDesign";

export function readJsonMap<T>(key: string): Record<string, T> {
  try {
    const raw = localStorage.getItem(key);
    if (!raw) return {};
    const parsed: unknown = JSON.parse(raw);
    return parsed && typeof parsed === "object" ? (parsed as Record<string, T>) : {};
  } catch {
    return {};
  }
}

const ACTIVE_KEY = "chalkline.activeScenario";
const STAGE_KEY = "chalkline.scenarioStage";

export function rememberActiveScenario(scenarioId: string): void {
  try {
    sessionStorage.setItem(ACTIVE_KEY, scenarioId);
  } catch {
    // Ignore storage errors.
  }
}

export function readActiveScenario(): string | null {
  try {
    return sessionStorage.getItem(ACTIVE_KEY);
  } catch {
    return null;
  }
}

type ScenarioDestination = ScenarioStageId | "history";

export function rememberScenarioStage(scenarioId: string, stage: ScenarioDestination): void {
  try {
    sessionStorage.setItem(STAGE_KEY, JSON.stringify({ scenarioId, stage }));
  } catch {
    // Ignore storage errors.
  }
}

export function consumeScenarioStage(scenarioId: string): ScenarioDestination | null {
  try {
    const raw = sessionStorage.getItem(STAGE_KEY);
    if (!raw) return null;
    const parsed = JSON.parse(raw) as { scenarioId?: string; stage?: ScenarioDestination };
    if (parsed.scenarioId !== scenarioId) return null;
    sessionStorage.removeItem(STAGE_KEY);
    return parsed.stage ?? null;
  } catch {
    return null;
  }
}

export interface LoopStepContext {
  scenario: EndToEndScenario;
  stageNumber: 1 | 2 | 3 | 4;
  stageId: ScenarioStageId;
  stageLabel: { vi: string; en: string };
  taskKind: UnifiedKind;
  taskId: string;
  backHref: string;
  backStage: ScenarioStageId;
  nextHref: string;
  nextStage?: ScenarioStageId;
  nextLabel: { vi: string; en: string };
}

/** Match the current workspace route to an active End-to-End Scenario step so the user
 *  always sees a clear Return + Next-Stage bar without hitting dead ends. */
export function matchScenarioStep(route: Route, activeId: string | null): LoopStepContext | null {
  // 1. Dedicated scenario SQL problems (sc-ecom-*, sc-click-*, sc-ride-*) always know their scenario.
  if (route.name === "practice" && route.area === "interviews" && route.item) {
    for (const sc of END_TO_END_SCENARIOS) {
      const idx = sc.queries.findIndex((q) => q.id === route.item);
      if (idx === -1) continue;
      const nextQuery = sc.queries[idx + 1];
      return {
        scenario: sc,
        stageNumber: 3,
        stageId: "coding",
        stageLabel: {
          vi: `Chặng 3/4 · SQL (${idx + 1}/${sc.queries.length})`,
          en: `Stage 3/4 · SQL (${idx + 1}/${sc.queries.length})`,
        },
        taskKind: "interview",
        taskId: route.item,
        backHref: hrefOf({ name: "practice", area: "scenarios", item: sc.id }),
        backStage: "coding",
        nextHref: nextQuery
          ? nextQuery.href
          : hrefOf({ name: "practice", area: "scenarios", item: sc.id }),
        nextStage: nextQuery ? undefined : "qa",
        nextLabel: nextQuery
          ? {
              vi: `Tiếp: Bài SQL ${idx + 2}/${sc.queries.length} →`,
              en: `Next: SQL ${idx + 2}/${sc.queries.length} →`,
            }
          : { vi: "Tiếp: Chặng 4 — Phản biện nhanh →", en: "Next: Stage 4 — Self-Check Q&A →" },
      };
    }
  }

  // 2. Modeling exercise opened from a scenario (requires activeScenario match so standalone Practice stays clean).
  if (route.name === "practice" && route.area === "modeling" && route.item && activeId) {
    const sc = END_TO_END_SCENARIOS.find(
      (s) => s.id === activeId && s.modeling.slug === route.item,
    );
    if (sc) {
      const firstSql = sc.queries[0];
      return {
        scenario: sc,
        stageNumber: 2,
        stageId: "modeling",
        stageLabel: { vi: "Chặng 2/4 · Data Modeling", en: "Stage 2/4 · Data Modeling" },
        taskKind: "modeling",
        taskId: sc.modeling.slug,
        backHref: hrefOf({ name: "practice", area: "scenarios", item: sc.id }),
        backStage: "modeling",
        nextHref: firstSql
          ? firstSql.href
          : hrefOf({ name: "practice", area: "scenarios", item: sc.id }),
        nextStage: firstSql ? undefined : "coding",
        nextLabel: { vi: "Tiếp: Chặng 3 — SQL / PySpark →", en: "Next: Stage 3 — SQL / PySpark →" },
      };
    }
  }

  // 3. Deep-dive System Design case opened from Stage 1 of a scenario.
  if (route.name === "system" && route.q && activeId) {
    const sc = END_TO_END_SCENARIOS.find(
      (s) => s.id === activeId && s.deepDesignLink?.href.includes(route.q ?? ""),
    );
    if (sc) {
      return {
        scenario: sc,
        stageNumber: 1,
        stageId: "design",
        stageLabel: {
          vi: "Chặng 1/4 · System Design (Case mở rộng)",
          en: "Stage 1/4 · System Design (Deep Dive)",
        },
        taskKind: "system",
        taskId: route.q,
        backHref: hrefOf({ name: "practice", area: "scenarios", item: sc.id }),
        backStage: "design",
        nextHref: sc.modeling.href,
        nextStage: "modeling",
        nextLabel: { vi: "Tiếp: Chặng 2 — Data Modeling →", en: "Next: Stage 2 — Data Modeling →" },
      };
    }
  }

  return null;
}

export const DESIGN_DRAFT_KEY = "chalkline.designDraft";
export function designPicks(scenario: EndToEndScenario, key = DESIGN_DRAFT_KEY) {
  const answers = readJsonMap<(number | null)[]>(key)[scenario.id];
  return scenario.designDecisions.map((d, i) => {
    const n = answers?.[i];
    return n != null && Number.isInteger(n) && d.options[n] ? n : null;
  });
}
export function loadDesign(scenario: EndToEndScenario) {
  const submitted = designPicks(scenario, DESIGN_STORAGE_KEY);
  const graded = submitted.every((p) => p !== null);
  const partial = designPicks(scenario);
  return { graded, answers: graded || !partial.some((p) => p !== null) ? submitted : partial };
}
