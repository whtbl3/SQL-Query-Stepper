import index, { bodies } from "virtual:chalkline-content";
import { useEffect, useState } from "react";
import type { FileLesson } from "./contract";

export const contentIndex = index;
/** The Python course (spec 061): its own index, its lessons found like SQL's. */
export const pythonIndex = index.python ?? null;
const everyLesson = [...index.lessons, ...(pythonIndex?.lessons ?? [])];
const byId = new Map(everyLesson.map((l) => [l.id, l]));
const bySlug = new Map(everyLesson.map((l) => [l.slug, l]));
const byLegacyId = new Map(
  index.lessons.filter((l) => l.replaces_legacy_id).map((l) => [l.replaces_legacy_id, l]),
);
export const resolveContent = (idOrSlug: string) =>
  byId.get(idOrSlug) ?? bySlug.get(idOrSlug) ?? byLegacyId.get(idOrSlug);
export const exercisesFor = (id: string) => resolveContent(id)?.exercises ?? [];
export const quizzesFor = (id: string) => resolveContent(id)?.quizzes ?? [];

// A lesson's body (its blocks) arrives on its own, when the lesson opens (2026-11-13); the
// index above carries everything else. Once loaded it is written into the lesson, so every
// later read is immediate.
const loading = new Map<string, Promise<void>>();

/** Whether the lesson's text is here to render. */
export function bodyReady(lesson: FileLesson): boolean {
  return !(lesson.id in bodies) || lesson.blocks.length > 0;
}

/** Fetches a lesson's body once; later calls share the same wait. */
export function loadLessonBody(lesson: FileLesson): Promise<void> {
  if (bodyReady(lesson)) return Promise.resolve();
  let wait = loading.get(lesson.id);
  if (!wait) {
    wait = bodies[lesson.id]().then(({ default: body }) => {
      lesson.blocks = body.blocks;
      if (lesson.en && body.en) lesson.en.blocks = body.en;
    });
    wait.catch(() => loading.delete(lesson.id));
    loading.set(lesson.id, wait);
  }
  return wait;
}

/** Ready once the lesson's body is here: true at once when it already is. */
export function useLessonBody(lesson: FileLesson | undefined): boolean {
  const [, arrived] = useState(0);
  const ready = !lesson || bodyReady(lesson);
  useEffect(() => {
    if (!lesson || bodyReady(lesson)) return;
    let live = true;
    loadLessonBody(lesson).then(
      () => live && arrived((n) => n + 1),
      () => live && arrived((n) => n + 1),
    );
    return () => {
      live = false;
    };
  }, [lesson]);
  return ready;
}
