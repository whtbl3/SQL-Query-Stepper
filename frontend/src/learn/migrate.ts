/** Progress saved before spec 045 named Basic's lessons by their number among lessons only,
 *  and each chapter's quiz and practices as one review ("basic-r2"). Every unit is now
 *  numbered 01–50 as in the author's outline, so those keys are moved once. Intermediate
 *  and Advanced had no content, so nothing was done there; their review keys are dropped. */

/** Old Basic lesson number → its unit number now. */
const BASIC_LESSONS: Record<number, number> = {
  1: 1,
  2: 2,
  3: 3,
  4: 4,
  5: 6,
  6: 7,
  7: 8,
  8: 9,
  9: 10,
  10: 5,
  11: 16,
  12: 17,
  13: 18,
  14: 19,
  15: 20,
  16: 25,
  17: 26,
  18: 27,
  19: 28,
  20: 32,
  21: 33,
  22: 34,
  23: 35,
  24: 36,
  25: 41,
  26: 42,
  27: 43,
  28: 44,
  29: 45,
};

/** Old Basic review → its chapter quiz unit, then its practice units. */
const BASIC_REVIEWS: Record<number, { quiz: number; practices: number[] }> = {
  2: { quiz: 11, practices: [12, 13, 14, 15] },
  3: { quiz: 21, practices: [22, 23, 24] },
  4: { quiz: 29, practices: [30, 31] },
  5: { quiz: 37, practices: [38, 39, 40] },
  6: { quiz: 46, practices: [47, 48, 49, 50] },
};

const basic = (n: number) => `basic-${String(n).padStart(2, "0")}`;

/** The keys an old "<unit>/<step>" key (or "<unit>/practice-N", one exercise) becomes. */
export function moveKey(key: string): string[] {
  const [unit, step] = key.split("/");
  const lesson = /^basic-(\d\d)$/.exec(unit);
  if (lesson) {
    const now = BASIC_LESSONS[Number(lesson[1])];
    return now ? [`${basic(now)}/${step}`] : [];
  }
  const review = /^(\w+)-r(\d+)$/.exec(unit);
  if (review) {
    const moved = review[1] === "basic" ? BASIC_REVIEWS[Number(review[2])] : undefined;
    if (!moved) return [];
    if (step === "quiz") return [`${basic(moved.quiz)}/quiz`];
    if (step === "practice") return moved.practices.map((n) => `${basic(n)}/practice`);
    // One exercise of the review's practice: the practice unit it became, whose only one it is.
    const exercise = /^practice-(\d+)$/.exec(step ?? "");
    const at = exercise ? moved.practices[Number(exercise[1]) - 1] : undefined;
    return at ? [`${basic(at)}/practice-1`] : [];
  }
  return [key];
}

export function moveKeys(keys: string[]): string[] {
  return [...new Set(keys.flatMap(moveKey))];
}

/** "Continue" goes to the same place; a review's practice opens its first practice unit. */
export function moveLast(last: string | null): string | null {
  return last ? (moveKey(last)[0] ?? null) : null;
}

export function moveDays(days: Record<string, string>): Record<string, string> {
  const moved: Record<string, string> = {};
  for (const [key, day] of Object.entries(days)) {
    for (const to of moveKey(key)) moved[to] = day;
  }
  return moved;
}
