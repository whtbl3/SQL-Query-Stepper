import { describe, expect, it } from "vitest";
import { hrefOf, parseRoute } from "./router";

describe("routes", () => {
  it("opens Home on an empty, unknown or old hash", () => {
    for (const hash of ["", "#/", "#/nowhere", "#/map/where-null", "#/learn/where-null/1"]) {
      expect(parseRoute(hash)).toEqual({ name: "home" });
    }
  });

  it("reads a course tab, a lesson and the sandbox", () => {
    expect(parseRoute("#/course/basic")).toEqual({
      name: "course",
      course: "basic",
      tab: "outline",
    });
    expect(parseRoute("#/course/basic/map")).toEqual({
      name: "course",
      course: "basic",
      tab: "map",
    });
    expect(parseRoute("#/lesson/basic-09")).toEqual({ name: "lesson", lesson: "basic-09" });
    expect(parseRoute("", "/sandbox")).toEqual({ name: "sandbox" });
    expect(parseRoute("#/course/basic", "/sandbox/")).toEqual({ name: "sandbox" });
  });

  it("writes back what it reads", () => {
    for (const hash of ["#/", "#/course/basic", "#/course/advanced/map", "#/lesson/basic-15"]) {
      expect(hrefOf(parseRoute(hash))).toBe(`/${hash}`);
    }
    expect(hrefOf(parseRoute("", "/sandbox"))).toBe("/sandbox");
  });
});
