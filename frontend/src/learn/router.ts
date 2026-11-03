import { useEffect, useState } from "react";

/** The screens of the learning platform (spec 040). */
export type Route =
  | { name: "home" }
  | { name: "course"; course: string; tab: "outline" | "map" }
  | { name: "lesson"; lesson: string }
  | { name: "sandbox" };

/** The sandbox has a path of its own (`/sandbox`), so opening it always loads the page;
 *  the learning screens are hash routes on `/`. Anything unknown is Home. */
export function parseRoute(hash: string, pathname = "/"): Route {
  if (pathname.replace(/\/+$/, "") === "/sandbox") return { name: "sandbox" };
  const parts = hash
    .replace(/^#\/?/, "")
    .split("/")
    .filter((p) => p !== "")
    .map(decodeURIComponent);
  if (parts[0] === "sandbox") return { name: "sandbox" };
  if (parts[0] === "course" && parts[1]) {
    return { name: "course", course: parts[1], tab: parts[2] === "map" ? "map" : "outline" };
  }
  if (parts[0] === "lesson" && parts[1]) return { name: "lesson", lesson: parts[1] };
  return { name: "home" };
}

export function hrefOf(route: Route): string {
  switch (route.name) {
    case "sandbox":
      return "/sandbox";
    case "home":
      return "/#/";
    case "course":
      return `/#/course/${encodeURIComponent(route.course)}${route.tab === "map" ? "/map" : ""}`;
    case "lesson":
      return `/#/lesson/${encodeURIComponent(route.lesson)}`;
  }
}

export const lessonHref = (lesson: string) => hrefOf({ name: "lesson", lesson });
export const courseHref = (course: string, tab: "outline" | "map" = "outline") =>
  hrefOf({ name: "course", course, tab });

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
    return () => {
      window.removeEventListener("hashchange", update);
      window.removeEventListener("popstate", update);
    };
  }, []);
  return route;
}
