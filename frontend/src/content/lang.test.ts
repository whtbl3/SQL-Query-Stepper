import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { contentIndex } from "./index";
import {
  chapterTitle,
  contentLang,
  localizeLesson,
  sectionTitleIn,
  setContentLang,
  unitTitleIn,
} from "./lang";

const lesson = contentIndex.lessons.find((l) => l.id === "sql-basic-database-la-gi");

describe("lessons in Vietnamese or English (spec 060)", () => {
  // No browser here: a storage and a window that only remember and dispatch.
  beforeEach(() => {
    const kept = new Map<string, string>();
    vi.stubGlobal("localStorage", {
      getItem: (key: string) => kept.get(key) ?? null,
      setItem: (key: string, value: string) => kept.set(key, value),
    });
    vi.stubGlobal("window", { dispatchEvent: () => true });
  });
  afterEach(() => vi.unstubAllGlobals());

  it("reads a translated lesson in English and keeps everything but the words", () => {
    if (!lesson?.en) throw new Error("lesson 01 should have English");
    const english = localizeLesson(lesson, "en");
    expect(english.title).toBe("What is a database?");
    expect(english.quizzes[0].prompt).toMatch(/^In Chalkline Store/);
    expect(english.id).toBe(lesson.id);
    expect(english.replaces_legacy_id).toBe("basic-01");
    expect(localizeLesson(lesson, "vi")).toBe(lesson);
  });

  it("leaves an untranslated lesson as written", () => {
    const plain = contentIndex.lessons.find((l) => !l.en);
    if (!plain) throw new Error("expected an untranslated lesson");
    expect(localizeLesson(plain, "en")).toBe(plain);
  });

  it("names chapters, sections and units in the chosen language", () => {
    const chapter = contentIndex.chapters.find((c) => c.id === "sql-du-lieu-database");
    expect(chapterTitle(chapter, "en")).toBe("Data & Databases");
    expect(chapterTitle(chapter, "vi")).toBe("Dữ liệu & Database");
    expect(sectionTitleIn({ id: "sql-du-lieu-database", title: "x" }, "en")).toBe(
      "Data & Databases",
    );
    expect(unitTitleIn({ id: "basic-01", title: "Database là gì?" }, "en")).toBe(
      "What is a database?",
    );
  });

  it("remembers the choice", () => {
    setContentLang("en");
    expect(contentLang()).toBe("en");
    setContentLang("vi");
    expect(contentLang()).toBe("vi");
  });
});
