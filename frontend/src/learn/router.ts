import { useEffect, useState } from "react";

/** The screens of the learning platform (spec 040), one per hash route. */
export type Route =
  | { name: "map"; topic: string | null }
  | { name: "lesson"; topic: string; part: number }
  | { name: "sandbox" };

/** The sandbox has a path of its own (`/sandbox`), so opening it always loads the page;
 *  the learning screens are hash routes on `/`. */
export function parseRoute(hash: string, pathname = "/"): Route {
  if (pathname.replace(/\/+$/, "") === "/sandbox") return { name: "sandbox" };
  const parts = hash
    .replace(/^#\/?/, "")
    .split("/")
    .filter((p) => p !== "")
    .map(decodeURIComponent);
  if (parts[0] === "sandbox") return { name: "sandbox" };
  if (parts[0] === "learn" && parts[1]) {
    const part = Number.parseInt(parts[2] ?? "0", 10);
    return { name: "lesson", topic: parts[1], part: Number.isFinite(part) && part > 0 ? part : 0 };
  }
  if (parts[0] === "map" && parts[1]) return { name: "map", topic: parts[1] };
  return { name: "map", topic: null };
}

export function hrefOf(route: Route): string {
  switch (route.name) {
    case "sandbox":
      return "/sandbox";
    case "lesson":
      return `/#/learn/${encodeURIComponent(route.topic)}/${route.part}`;
    case "map":
      return route.topic ? `/#/map/${encodeURIComponent(route.topic)}` : "/#/";
  }
}

/** The route in the address bar, kept up to date. */
export function useRoute(): Route {
  const [route, setRoute] = useState(() =>
    parseRoute(window.location.hash, window.location.pathname),
  );
  useEffect(() => {
    const update = () => setRoute(parseRoute(window.location.hash, window.location.pathname));
    window.addEventListener("hashchange", update);
    return () => window.removeEventListener("hashchange", update);
  }, []);
  return route;
}
