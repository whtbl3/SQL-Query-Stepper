import { useEffect, useState } from "react";
import type { FileLesson } from "./contract";
import { contentIndex, pythonIndex, resolveContent } from "./index";

/** The language lessons and modeling exercises are read in (spec 060): English where a
 *  lesson has its English text, or Vietnamese. The interface itself stays English (spec 056);
 *  only content, quizzes, exercises and their feedback, and titles follow this. */
export type ContentLang = "vi" | "en";

const KEY = "chalkline.content-lang";
const CHANGED = "chalkline:content-lang";

/** The remembered choice; at first, English (chat 2026-11-13: "mặc định để tiếng anh"). A
 *  choice made earlier on a modeling exercise's switch counts too. */
export function contentLang(): ContentLang {
  try {
    const stored = localStorage.getItem(KEY) ?? localStorage.getItem("chalkline_modeling_lang");
    if (stored === "vi" || stored === "en") return stored;
  } catch {
    /* No storage: English. */
  }
  return "en";
}

export function setContentLang(lang: ContentLang): void {
  try {
    localStorage.setItem(KEY, lang);
  } catch {
    /* Kept for this visit only. */
  }
  window.dispatchEvent(new Event(CHANGED));
}

/** The current language, kept in step across every screen that reads it. */
export function useContentLang(): [ContentLang, (lang: ContentLang) => void] {
  const [lang, setLang] = useState(contentLang);
  useEffect(() => {
    const changed = () => setLang(contentLang());
    window.addEventListener(CHANGED, changed);
    window.addEventListener("storage", changed);
    return () => {
      window.removeEventListener(CHANGED, changed);
      window.removeEventListener("storage", changed);
    };
  }, []);
  return [lang, setContentLang];
}

/** The lesson as read in `lang`: its English words where it has them, else as written. */
export function localizeLesson(lesson: FileLesson, lang: ContentLang): FileLesson {
  if (lang !== "en" || !lesson.en) return lesson;
  return { ...lesson, ...lesson.en, read_in: "en" };
}

/** Whether `lesson` is actually shown in English for `lang`. */
export const readsEnglish = (lesson: FileLesson | undefined, lang: ContentLang) =>
  lang === "en" && Boolean(lesson?.en);

/** A chapter's title in `lang`. */
export const chapterTitle = (
  chapter: { title: string; title_en?: string | null } | undefined,
  lang: ContentLang,
) => (chapter ? (lang === "en" && chapter.title_en) || chapter.title : undefined);

/** A course unit's title in `lang`: its lesson's English title where it has one. */
export function unitTitleIn(unit: { id: string; title: string }, lang: ContentLang): string {
  if (lang !== "en") return unit.title;
  return resolveContent(unit.id)?.en?.title ?? unit.title;
}

const chapterOf = (id: string) =>
  contentIndex.chapters.find((c) => c.id === id) ?? pythonIndex?.chapters.find((c) => c.id === id);

/** A course section's title in `lang`: its chapter's English title where it has one. */
export function sectionTitleIn(
  section: { id: string; title: string; titleEn?: string },
  lang: ContentLang,
): string {
  if (lang !== "en") return section.title;
  return section.titleEn ?? chapterOf(section.id)?.title_en ?? section.title;
}

/** A chapter's introduction in `lang` (the Python course's contents, spec 061). */
export function sectionIntroIn(section: { id: string }, lang: ContentLang): string | undefined {
  const chapter = chapterOf(section.id);
  return chapter ? (lang === "en" && chapter.description_en) || chapter.description : undefined;
}

/** A lesson's one-line aim in `lang`. */
export function unitAimIn(unit: { id: string }, lang: ContentLang): string | undefined {
  const lesson = resolveContent(unit.id);
  return lesson ? (lang === "en" && lesson.en?.description) || lesson.description : undefined;
}

/** A dataset table's or column's description in the language its lesson is read in. */
export const describedIn = (
  item: { description: string; description_en?: string } | undefined,
  lesson: Pick<FileLesson, "read_in">,
) => (item ? (lesson.read_in === "en" && item.description_en) || item.description : undefined);
