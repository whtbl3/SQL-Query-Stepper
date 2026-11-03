import { describe, expect, it } from "vitest";
import { hrefOf, parseRoute } from "./router";

describe("routes", () => {
  it("opens Home on an empty, unknown or old hash", () => {
    for (const hash of ["", "#/", "#/nowhere", "#/map/where-null", "#/learn/where-null/1"]) {
      expect(parseRoute(hash)).toEqual({ name: "home" });
    }
  });

  it("reads a course tab, a lesson or review step, and the sandbox", () => {
    expect(parseRoute("#/course/basic/map")).toEqual({
      name: "course",
      course: "basic",
      tab: "map",
    });
    expect(parseRoute("#/lesson/basic-09/quiz")).toEqual({
      name: "unit",
      kind: "lesson",
      unit: "basic-09",
      step: "quiz",
    });
    expect(parseRoute("#/lesson/basic-09")).toMatchObject({ step: null });
    expect(parseRoute("#/lesson/basic-09/nope")).toMatchObject({ step: null });
    expect(parseRoute("#/review/basic-r2/practice")).toMatchObject({
      kind: "review",
      unit: "basic-r2",
    });
    expect(parseRoute("", "/sandbox")).toEqual({ name: "sandbox" });
  });

  it("writes back what it reads", () => {
    for (const hash of [
      "#/",
      "#/course/basic",
      "#/course/advanced/map",
      "#/lesson/basic-09/learn",
      "#/review/basic-r2",
    ]) {
      expect(hrefOf(parseRoute(hash))).toBe(`/${hash}`);
    }
    expect(hrefOf(parseRoute("", "/sandbox"))).toBe("/sandbox");
  });
});
