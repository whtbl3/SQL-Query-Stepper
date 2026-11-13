import { useEffect, useState } from "react";
import type { FileLesson } from "./contract";
import { contentIndex, resolveContent } from "./index";

/** The language lessons are read in (spec 060): Vietnamese, or English where a lesson has
 *  its English text. The interface itself stays English (spec 056); only lesson content,
 *  its quizzes, exercises and their feedback, and lesson and chapter titles follow this. */
export type ContentLang = "vi" | "en";

const KEY = "chalkline.content-lang";
const CHANGED = "chalkline:content-lang";

/** The remembered choice; at first, Vietnamese, the language the lessons are written in
 *  (many learners here browse in English, so the browser's language does not decide). */
export function contentLang(): ContentLang {
  try {
    const stored = localStorage.getItem(KEY);
    if (stored === "vi" || stored === "en") return stored;
  } catch {
    /* No storage: the lessons as written. */
  }
  return "vi";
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

/** A course section's title in `lang`: its chapter's English title where it has one. */
export function sectionTitleIn(section: { id: string; title: string }, lang: ContentLang): string {
  if (lang !== "en") return section.title;
  return contentIndex.chapters.find((c) => c.id === section.id)?.title_en ?? section.title;
}

/** A dataset table's or column's description in the language its lesson is read in. */
export const describedIn = (
  item: { description: string; description_en?: string } | undefined,
  lesson: Pick<FileLesson, "read_in">,
) => (item ? (lesson.read_in === "en" && item.description_en) || item.description : undefined);
