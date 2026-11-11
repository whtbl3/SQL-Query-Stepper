import { describe, expect, it } from "vitest";
import { hrefOf, parseRoute } from "./router";

describe("routes", () => {
  it("opens Home on an empty, unknown or old hash", () => {
    for (const hash of [
      "",
      "#/",
      "#/nowhere",
      "#/map/where-null",
      "#/learn/where-null/1",
      "#/review/basic-r2/practice",
    ]) {
      expect(parseRoute(hash)).toEqual({ name: "home" });
    }
  });

  it("reads a course tab, a unit's step, and the sandbox", () => {
    expect(parseRoute("#/course/basic/map")).toEqual({
      name: "course",
      course: "basic",
      tab: "map",
    });
    expect(parseRoute("#/lesson/basic-09/quiz")).toEqual({
      name: "unit",
      unit: "basic-09",
      step: "quiz",
    });
    expect(parseRoute("#/lesson/basic-09")).toMatchObject({ step: null });
    expect(parseRoute("#/lesson/basic-09/nope")).toMatchObject({ step: null });
    expect(parseRoute("", "/sandbox")).toEqual({ name: "sandbox" });
  });

  it("writes back what it reads", () => {
    for (const hash of [
      "#/",
      "#/course/basic",
      "#/course/advanced/map",
      "#/lesson/basic-09/learn",
      "#/lesson/basic-11",
    ]) {
      expect(hrefOf(parseRoute(hash))).toBe(`/${hash}`);
    }
    expect(hrefOf(parseRoute("", "/sandbox"))).toBe("/sandbox");
  });

  it("reads the two Practice pages and gives their addresses back", () => {
    for (const area of ["modeling", "interviews"] as const) {
      expect(parseRoute(`#/practice/${area}`)).toEqual({
        name: "practice",
        area,
      });
      expect(hrefOf({ name: "practice", area })).toBe(`/#/practice/${area}`);
    }
    expect(parseRoute("#/practice/unknown")).toEqual({ name: "home" });
  });
});
