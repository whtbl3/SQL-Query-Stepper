import { beforeEach, describe, expect, it, vi } from "vitest";
import { clampEditorShare, readEditorShare, readNatural, writeEditorShare } from "./theme";

describe("editor width", () => {
  // Tests run without a browser: a small in-memory localStorage.
  beforeEach(() => {
    const store = new Map<string, string>();
    vi.stubGlobal("localStorage", {
      getItem: (k: string) => store.get(k) ?? null,
      setItem: (k: string, v: string) => store.set(k, v),
    });
  });

  it("starts at 35 % and is remembered", () => {
    expect(readEditorShare()).toBe(0.35);
    writeEditorShare(0.5);
    expect(readEditorShare()).toBe(0.5);
  });

  it("stays between 25 % and 60 %", () => {
    expect(clampEditorShare(0.1)).toBe(0.25);
    expect(clampEditorShare(0.9)).toBe(0.6);
    localStorage.setItem("sqlstepper.editor-share", "0.95");
    expect(readEditorShare()).toBe(0.6);
  });

  it("ignores a broken value and blocked storage", () => {
    localStorage.setItem("sqlstepper.editor-share", "wide");
    expect(readEditorShare()).toBe(0.35);
    vi.stubGlobal("localStorage", undefined);
    expect(readEditorShare()).toBe(0.35);
    expect(() => writeEditorShare(0.4)).not.toThrow();
  });
});

describe("natural wording", () => {
  it("is off on every visit, whatever was stored before (spec 043)", () => {
    const store = new Map<string, string>([["sqlstepper.natural", "on"]]);
    vi.stubGlobal("localStorage", { getItem: (k: string) => store.get(k) ?? null });
    expect(readNatural()).toBe(false);
  });
});
