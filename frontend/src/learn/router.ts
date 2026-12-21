import { useEffect, useState } from "react";
import type { StepId } from "./curriculum";
import { SYSTEM_SECTIONS, type SystemSection } from "./system/sections";

const STEPS: StepId[] = ["learn", "quiz", "practice"];

/** Practice's areas; "data-engineer" is the Data Engineer track (spec 066). */
export type PracticeArea =
  | "scenarios"
  | "modeling"
  | "interviews"
  | "troubleshooting"
  | "compare"
  | "data-engineer"
  | "interview-reports";
const AREAS: PracticeArea[] = [
  "scenarios",
  "modeling",
  "interviews",
  "troubleshooting",
  "compare",
  "data-engineer",
  "interview-reports",
];

export const isPythonProblem = (id: string) => id.startsWith("pyi-");

/** The screens of the learning platform (spec 040). */
export type Route =
  | { name: "home" }
  | { name: "course"; course: string; tab: "outline" | "map" }
  | { name: "unit"; unit: string; step: StepId | null }
  | { name: "draft-preview"; lesson: string; step?: StepId | null }
  | {
      name: "practice";
      area: PracticeArea;
      item?: string;
      engine?: "pyspark";
      /** Preserve the selected interview topic while moving through its problems. */
      topic?: string;
    }
  /** System Design (spec 067): #/system/<section>[/<item>[/<sub>]], sub a pattern of a group. */
  | {
      name: "system";
      section: SystemSection;
      item?: string;
      sub?: string;
      tab?: SystemTab;
      /** The question open in the workspace: #/system/pattern/<group>[/<pattern>]/<tab>/<id>. */
      q?: string;
    }
  | { name: "sandbox" }
  | { name: "pricing" }
  | { name: "profile" }
  /** Authoring a problem (spec 068): #/author/sql, for the authors only (the server checks). */
  | { name: "author"; language?: "python" };

/** The sandbox has a path of its own (`/sandbox`), so opening it always loads the page;
 *  the learning screens are hash routes on `/`. Anything unknown is Home. */
/** System Design tabs (2026-12-03): a group reads as Patterns (no tab), Concepts, Questions
 *  (all of them, or only the mixed ones as "practice") and Design cases; a pattern as Reference
 *  (no tab) and Questions. A question id after a list tab opens it in the workspace. */
export type SystemTab = "interview" | "concepts" | "practice" | "cases" | "questions";
const GROUP_TABS = ["concepts", "questions", "practice", "cases"] as const;

export function parseRoute(hash: string, pathname = "/"): Route {
  const route = parseRouteAll(hash, pathname);
  if (!INTERVIEWS_ONLY) return route;
  if (
    route.name === "sandbox" ||
    route.name === "profile" ||
    route.name === "system" ||
    route.name === "author"
  )
    return route;
  if (route.name === "practice" && route.area !== "data-engineer") return route;
  return { name: "practice", area: "interviews" };
}

/** Courses, modeling, Data Engineer and plans are hidden for now (2026-12-02): only
 *  Interviews and Data modeling are open. Set to false to bring them all back. The e2e build keeps them. */
export const INTERVIEWS_ONLY = import.meta.env.MODE !== "e2e" && import.meta.env.MODE !== "test";

function parseRouteAll(hash: string, pathname = "/"): Route {
  if (pathname.replace(/\/+$/, "") === "/sandbox") return { name: "sandbox" };
  const routeHash = hash.replace(/^#\/?/, "");
  const queryIndex = routeHash.indexOf("?");
  const routePath = queryIndex < 0 ? routeHash : routeHash.slice(0, queryIndex);
  const query = new URLSearchParams(queryIndex < 0 ? "" : routeHash.slice(queryIndex + 1));
  const topic = query.get("topic") || undefined;
  const parts = routePath
    .split("/")
    .filter((p) => p !== "")
    .map(decodeURIComponent);
  if (parts[0] === "sandbox") return { name: "sandbox" };
  if (parts[0] === "pricing") return { name: "pricing" };
  if (parts[0] === "author")
    return parts[1] === "python" ? { name: "author", language: "python" } : { name: "author" };
  if (parts[0] === "system") {
    const section = SYSTEM_SECTIONS.find((id) => id === parts[1]) ?? "roadmap";
    if (!parts[2]) return { name: "system", section };
    // Data Quality and Governance live under Patterns & Principles; old Tool URLs redirect cleanly.
    if (section === "tool" && (parts[2] === "quality" || parts[2] === "governance")) {
      const targetItem = parts[2] === "quality" ? "data-quality" : "governance";
      if (parts[3] === "interview") {
        return {
          name: "system",
          section: "pattern",
          item: targetItem,
          tab: "interview",
          ...(parts[4] ? { q: parts[4] } : {}),
        };
      }
      return { name: "system", section: "pattern", item: targetItem };
    }
    if ((section === "tool" || section === "pattern") && parts[3] === "interview") {
      return {
        name: "system",
        section,
        item: parts[2],
        tab: "interview",
        ...(parts[4] ? { q: parts[4] } : {}),
      };
    }
    // A group's tab sits where a pattern would (#/system/pattern/<group>/concepts); a
    // pattern's tab comes after it (#/system/pattern/<group>/<pattern>/questions).
    const groupTab = GROUP_TABS.find((tab) => tab === parts[3]);
    if (groupTab)
      return parts[4]
        ? { name: "system", section, item: parts[2], tab: groupTab, q: parts[4] }
        : { name: "system", section, item: parts[2], tab: groupTab };
    if (!parts[3]) return { name: "system", section, item: parts[2] };
    if (parts[4] !== "questions") return { name: "system", section, item: parts[2], sub: parts[3] };
    return parts[5]
      ? { name: "system", section, item: parts[2], sub: parts[3], tab: "questions", q: parts[5] }
      : { name: "system", section, item: parts[2], sub: parts[3], tab: "questions" };
  }
  if (parts[0] === "profile") return { name: "profile" };
  if (parts[0] === "practice" && AREAS.includes(parts[1] as PracticeArea)) {
    const area = parts[1] as PracticeArea;
    // Modeling and interview exercises each have a stable address of their own.
    if (parts[2])
      return {
        name: "practice",
        area,
        item: parts[2],
        ...(area === "interviews" && parts[3] === "pyspark" ? { engine: "pyspark" as const } : {}),
        ...(area === "interviews" && topic ? { topic } : {}),
      };
    return { name: "practice", area, ...(area === "interviews" && topic ? { topic } : {}) };
  }
  if (parts[0] === "course" && parts[1]) {
    return {
      name: "course",
      course: parts[1],
      tab: parts[2] === "map" ? "map" : "outline",
    };
  }
  if (import.meta.env.DEV && parts[0] === "preview" && parts[1] === "lesson" && parts[2]) {
    const step = STEPS.find((item) => item === parts[3]) ?? null;
    return {
      name: "draft-preview",
      lesson: parts[2],
      ...(step ? { step } : {}),
    };
  }
  // Every unit, lesson or chapter quiz or practice, is at #/lesson/<id> (spec 045); the
  // chapter reviews' #/review/ addresses are gone and open Home.
  if (parts[0] === "lesson" && parts[1]) {
    const step = STEPS.find((s) => s === parts[2]) ?? null;
    return { name: "unit", unit: parts[1], step };
  }
  return { name: "home" };
}

export function hrefOf(route: Route): string {
  switch (route.name) {
    case "sandbox":
      return "/sandbox";
    case "home":
      return "/#/";
    case "pricing":
      return "/#/pricing";
    case "author":
      return `/#/author/${route.language ?? "sql"}`;
    case "profile":
      return "/#/profile";
    case "system":
      return `/#/system/${route.section}${route.item ? `/${encodeURIComponent(route.item)}` : ""}${route.item && route.sub ? `/${encodeURIComponent(route.sub)}` : ""}${route.item && route.tab ? `/${route.tab}` : ""}${route.item && route.tab && route.q ? `/${encodeURIComponent(route.q)}` : ""}`;
    case "practice":
      return `/#/practice/${route.area}${route.item ? `/${encodeURIComponent(route.item)}` : ""}${route.engine ? `/${route.engine}` : ""}${route.topic ? `?topic=${encodeURIComponent(route.topic)}` : ""}`;
    case "course":
      return `/#/course/${encodeURIComponent(route.course)}${route.tab === "map" ? "/map" : ""}`;
    case "unit":
      return `/#/lesson/${encodeURIComponent(route.unit)}${route.step ? `/${route.step}` : ""}`;
    case "draft-preview":
      return `/#/preview/lesson/${encodeURIComponent(route.lesson)}${route.step ? `/${route.step}` : ""}`;
  }
}

/** The address of a unit, at one step or at its first open step. */
export const unitHref = (unit: { id: string }, step?: StepId) =>
  hrefOf({ name: "unit", unit: unit.id, step: step ?? null });
export const previewNextHref = (next: {
  id: string;
  status: "draft" | "published";
  replaces_legacy_id?: string | null;
}) =>
  next.status === "draft"
    ? hrefOf({ name: "draft-preview", lesson: next.id })
    : unitHref({ id: next.replaces_legacy_id ?? next.id }, "learn");
export const courseHref = (course: string, tab: "outline" | "map" = "outline") =>
  hrefOf({ name: "course", course, tab });

const ROUTE_EVENT = "sqlstepper:route";

/** Go to a learning screen without leaving the page: the address changes and the screen
 *  follows at once, whether or not the browser fires `hashchange` for it. */
export function navigate(href: string): void {
  const url = new URL(href, window.location.href);
  if (url.href !== window.location.href) window.history.pushState(null, "", url.href);
  window.dispatchEvent(new Event(ROUTE_EVENT));
}

/** A click on a link to a learning screen (`/#/…`) is routed here instead of by the
 *  browser; other links, and clicks with a modifier key, are left alone. */
export function routeClick(event: MouseEvent): void {
  if (event.defaultPrevented || event.button !== 0) return;
  if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  const link = (event.target as Element | null)?.closest?.("a[href]");
  const href = link?.getAttribute("href");
  if (!href?.startsWith("/#/") || link?.getAttribute("target")) return;
  event.preventDefault();
  navigate(href);
}

/** The route in the address bar, kept up to date. */
export function useRoute(): Route {
  const [route, setRoute] = useState(() =>
    parseRoute(window.location.hash, window.location.pathname),
  );
  useEffect(() => {
    const update = () => setRoute(parseRoute(window.location.hash, window.location.pathname));
    // `popstate` too: back and forward, and history changes that fire no `hashchange`.
    window.addEventListener("hashchange", update);
    window.addEventListener("popstate", update);
    window.addEventListener(ROUTE_EVENT, update);
    document.addEventListener("click", routeClick);
    return () => {
      window.removeEventListener("hashchange", update);
      window.removeEventListener("popstate", update);
      window.removeEventListener(ROUTE_EVENT, update);
      document.removeEventListener("click", routeClick);
    };
  }, []);
  return route;
}
