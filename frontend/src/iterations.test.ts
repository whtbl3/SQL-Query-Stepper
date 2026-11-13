import { describe, expect, it } from "vitest";
import type { Step } from "./api";
import { roundGroups, roundStrip } from "./iterations";
import { speak } from "./lang";

// These tests read the Vietnamese half of t(vi, en); the app speaks English (spec 056).
speak("vi");

const step = (chosen: number | null): Step => ({
  kind: "iterations",
  label: "ITERATIONS chain",
  sql: "",
  columns: ["round", "name"],
  rows: [
    [0, "Hoa"],
    [1, "Khanh"],
    [1, "Lan"],
    [2, "Minh"],
  ],
  row_status: ["kept", "kept", "kept", "kept"],
  reasons: [null, null, null, null],
  source_names: [],
  sources: [],
  detail: {
    cte: "chain",
    chosen,
    round_of_row: [0, 1, 1, 2],
    rounds: [
      { round: 0, read: 0, added: 1, dropped: 0 },
      { round: 1, read: 1, added: 2, dropped: 0 },
      { round: 2, read: 2, added: 1, dropped: 0 },
      { round: 3, read: 1, added: 0, dropped: 0 },
    ],
  },
});

describe("roundGroups", () => {
  it("shows the rounds before the one being run, its input stressed", () => {
    expect(roundGroups(step(2))).toEqual([
      { round: 0, source: "phần khởi đầu", rows: [0], input: false },
      { round: 1, source: "từ 1 dòng của vòng 0", rows: [1, 2], input: true },
    ]);
  });

  it("shows every round when no round is chosen", () => {
    expect(roundGroups(step(null)).map((g) => g.round)).toEqual([0, 1, 2, 3]);
  });
});

describe("roundStrip", () => {
  it("counts rounds already run and hides the later ones", () => {
    expect(roundStrip(step(2))).toEqual([
      { round: 0, state: "done", text: "1 dòng" },
      { round: 1, state: "done", text: "2 dòng" },
      { round: 2, state: "current", text: "đang chạy" },
      { round: 3, state: "later", text: "···" },
    ]);
    expect(roundStrip(step(null)).at(-1)).toEqual({ round: 3, state: "done", text: "dừng" });
  });
});
