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
  if (lesson.premium) return loadedPremium.has(lesson.id) || lessonLocked(lesson);
  return !(lesson.id in bodies) || lesson.blocks.length > 0;
}

/** A Premium lesson the server would not send: the viewer has no Premium (spec 063). */
export class PremiumRequired extends Error {
  constructor() {
    super("This is part of Chalkline Premium.");
    this.name = "PremiumRequired";
  }
}
const loadedPremium = new Set<string>();
const lockedPremium = new Set<string>();
/** Whether opening this Premium lesson was refused. */
export function lessonLocked(lesson: FileLesson): boolean {
  return Boolean(lesson.premium) && lockedPremium.has(lesson.id);
}
/** Forget refusals, so a lesson is asked for again (after a code is redeemed or a sign-in). */
export function forgetLocks(): void {
  lockedPremium.clear();
  for (const id of [...loading.keys()]) loading.delete(id);
}

type Moved = Pick<FileLesson, "blocks" | "exercises" | "quizzes">;
async function premiumBody(lesson: FileLesson): Promise<void> {
  const response = await fetch(`/api/premium/lesson/${encodeURIComponent(lesson.id)}`, {
    credentials: "same-origin",
  });
  if (response.status === 402) {
    lockedPremium.add(lesson.id);
    throw new PremiumRequired();
  }
  if (!response.ok) throw new Error(`The lesson could not load (${response.status})`);
  const body = (await response.json()) as Moved & { en: Moved | null };
  lesson.blocks = body.blocks;
  lesson.exercises = body.exercises;
  lesson.quizzes = body.quizzes;
  if (lesson.en && body.en) Object.assign(lesson.en, body.en);
  loadedPremium.add(lesson.id);
}

/** Fetches a lesson's body once; later calls share the same wait. */
export function loadLessonBody(lesson: FileLesson): Promise<void> {
  if (bodyReady(lesson) && !lessonLocked(lesson)) return Promise.resolve();
  let wait = loading.get(lesson.id);
  if (!wait) {
    wait = lesson.premium
      ? premiumBody(lesson)
      : bodies[lesson.id]().then(({ default: body }) => {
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
