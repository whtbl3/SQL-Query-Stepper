import { describe, expect, it } from "vitest";
import { hrefOf, parseRoute } from "./router";

describe("hash routes", () => {
  it("opens the map on an empty hash or an unknown route", () => {
    expect(parseRoute("")).toEqual({ name: "map", topic: null });
    expect(parseRoute("#/")).toEqual({ name: "map", topic: null });
    expect(parseRoute("#/nowhere")).toEqual({ name: "map", topic: null });
  });

  it("reads the sandbox, a picked topic and a lesson part", () => {
    expect(parseRoute("", "/sandbox")).toEqual({ name: "sandbox" });
    expect(parseRoute("#/map/ctes", "/sandbox/")).toEqual({ name: "sandbox" });
    expect(parseRoute("#/map/where-null")).toEqual({ name: "map", topic: "where-null" });
    expect(parseRoute("#/learn/where-null/2")).toEqual({
      name: "lesson",
      topic: "where-null",
      part: 2,
    });
  });

  it("starts a lesson at its first part when the part is missing or bad", () => {
    expect(parseRoute("#/learn/joins")).toEqual({ name: "lesson", topic: "joins", part: 0 });
    expect(parseRoute("#/learn/joins/x")).toEqual({ name: "lesson", topic: "joins", part: 0 });
    expect(parseRoute("#/learn/joins/-3")).toEqual({ name: "lesson", topic: "joins", part: 0 });
  });

  it("writes back what it reads", () => {
    for (const hash of ["#/", "#/map/ctes", "#/learn/ctes/1"]) {
      expect(hrefOf(parseRoute(hash))).toBe(`/${hash}`);
    }
    expect(hrefOf(parseRoute("", "/sandbox"))).toBe("/sandbox");
  });
});
