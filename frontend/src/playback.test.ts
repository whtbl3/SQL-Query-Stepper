import { beforeEach, describe, expect, it, vi } from "vitest";
import type { Step } from "./api";
import {
  SPEEDS,
  announcement,
  play,
  readSpeed,
  segments,
  stepAt,
  tick,
  writeSpeed,
} from "./playback";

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

describe("segments", () => {
  it("gives each step its clause colour, label and where a group starts", () => {
    const steps = [
      step("from", "FROM orders", "big"),
      step("where", "WHERE x > 1", "big"),
      step("from", "FROM big"),
      step("setop", "UNION"),
    ];
    expect(segments(steps)).toEqual([
      { colorVar: "--clause-from", label: "Step 1: FROM orders (big)", groupStart: false },
      { colorVar: "--clause-where", label: "Step 2: WHERE x > 1 (big)", groupStart: false },
      { colorVar: "--clause-from", label: "Step 3: FROM big", groupStart: true },
      { colorVar: "--clause-setop", label: "Step 4: UNION", groupStart: false },
    ]);
  });
});

describe("announcement", () => {
  it("names the step, its position and its group", () => {
    expect(announcement(step("where", "WHERE x > 1"), 4, 17)).toBe("Step 5 of 17: WHERE x > 1");
    expect(announcement(step("from", "FROM orders", "big"), 0, 3)).toBe(
      "Step 1 of 3: FROM orders, in big",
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
    expect(SPEEDS.fast).toBe(1500);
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
