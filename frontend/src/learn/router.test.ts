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

  it("deep-links to a tool interview question and the PySpark workbench", () => {
    const interview = {
      name: "system",
      section: "tool",
      item: "spark",
      tab: "interview",
      q: "trip-duration-udf",
    } as const;
    const practice = {
      name: "practice",
      area: "interviews",
      item: "qa-trip-duration-udf",
      engine: "pyspark",
    } as const;
    for (const route of [interview, practice]) {
      expect(parseRoute(hrefOf(route).slice(1))).toEqual(route);
    }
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

  it("gives each Data Modeling exercise an address of its own (spec 052)", () => {
    const route = { name: "practice", area: "modeling", item: "ecommerce-star" } as const;
    expect(parseRoute("#/practice/modeling/ecommerce-star")).toEqual(route);
    expect(hrefOf(route)).toBe("/#/practice/modeling/ecommerce-star");
    const interview = { name: "practice", area: "interviews", item: "second-salary" } as const;
    expect(parseRoute("#/practice/interviews/second-salary")).toEqual(interview);
    expect(hrefOf(interview)).toBe("/#/practice/interviews/second-salary");
  });
});
