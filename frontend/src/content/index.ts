import index from "virtual:chalkline-content";
export const contentIndex = index;
const byId = new Map(index.lessons.map((l) => [l.id, l]));
const bySlug = new Map(index.lessons.map((l) => [l.slug, l]));
export const resolveContent = (idOrSlug: string) => byId.get(idOrSlug) ?? bySlug.get(idOrSlug);
export const exercisesFor = (id: string) => resolveContent(id)?.exercises ?? [];
export const quizzesFor = (id: string) => resolveContent(id)?.quizzes ?? [];
