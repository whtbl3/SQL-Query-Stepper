import index from "virtual:chalkline-content";
export const contentIndex = index;
const byId = new Map(index.lessons.map((l) => [l.id, l]));
const bySlug = new Map(index.lessons.map((l) => [l.slug, l]));
const byLegacyId = new Map(
  index.lessons.filter((l) => l.replaces_legacy_id).map((l) => [l.replaces_legacy_id, l]),
);
export const resolveContent = (idOrSlug: string) =>
  byId.get(idOrSlug) ?? bySlug.get(idOrSlug) ?? byLegacyId.get(idOrSlug);
export const exercisesFor = (id: string) => resolveContent(id)?.exercises ?? [];
export const quizzesFor = (id: string) => resolveContent(id)?.quizzes ?? [];
