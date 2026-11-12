import { beforeEach, describe, expect, it, vi } from "vitest";
import type { Step } from "./api";
import { speak } from "./lang";
import { SPEEDS, announcement, play, readSpeed, stepAt, tick, writeSpeed } from "./playback";

// These tests read the Vietnamese half of t(vi, en); the app speaks English (spec 056).
speak("vi");

const step = (kind: string, label: string, scope: string | null = null): Step => ({
  kind,
  label,
  sql: "",
  columns: [],
  rows: [],
  row_status: [],
  reasons: [],
  source_names: [],
  sources: [],
  detail: null,
  scope,
});

describe("play and tick", () => {
  it("plays from the current step, or from step 1 when at the last", () => {
    expect(play(2, 5)).toBe(2);
    expect(play(4, 5)).toBe(0);
  });

  it("moves one step per tick and stops on the last", () => {
    expect(tick(0, 3)).toEqual({ current: 1, playing: true });
    expect(tick(1, 3)).toEqual({ current: 2, playing: false });
    expect(tick(2, 3)).toEqual({ current: 2, playing: false });
  });
});

describe("stepAt", () => {
  it("turns a position on the bar into a step", () => {
    expect(stepAt(0, 4)).toBe(0);
    expect(stepAt(0.3, 4)).toBe(1);
    expect(stepAt(0.99, 4)).toBe(3);
  });

  it("clamps positions outside the bar", () => {
    expect(stepAt(-0.5, 4)).toBe(0);
    expect(stepAt(1.5, 4)).toBe(3);
  });
});

describe("announcement", () => {
  it("names the step, its position and its group", () => {
    expect(announcement(step("where", "WHERE x > 1"), 4, 17)).toBe("Bước 5/17: WHERE x > 1");
    expect(announcement(step("from", "FROM orders", "big"), 0, 3)).toBe(
      "Bước 1/3: FROM orders, trong big",
    );
  });
});

describe("speed", () => {
  // Tests run without a browser: a small in-memory localStorage.
  beforeEach(() => {
    const store = new Map<string, string>();
    vi.stubGlobal("localStorage", {
      getItem: (k: string) => store.get(k) ?? null,
      setItem: (k: string, v: string) => store.set(k, v),
    });
  });

  it("starts fast and is remembered", () => {
    expect(SPEEDS.fast).toBe(1200);
    expect(readSpeed()).toBe("fast");
    writeSpeed("slow");
    expect(readSpeed()).toBe("slow");
  });

  it("ignores an unknown stored value", () => {
    localStorage.setItem("sqlstepper.speed", "constructor");
    expect(readSpeed()).toBe("fast");
  });

  it("falls back when storage is blocked", () => {
    vi.stubGlobal("localStorage", undefined);
    expect(readSpeed()).toBe("fast");
    expect(() => writeSpeed("slow")).not.toThrow();
  });
});
