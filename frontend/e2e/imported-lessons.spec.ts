import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { type Locator, type Page, expect, test } from "@playwright/test";

/** Basic Bài 12–18 and Intermediate Bài 01–18, each end to end on the real backend, the real
 *  seeded PostgreSQL and the private keys: the lesson runs its SQL, every quiz question and
 *  every practice exercise is answered in the page and graded by the server, and the progress
 *  is kept under the unit's ID (the legacy ID a lesson replaces, else its stable ID).
 *  The answers are read here, in the test runner, never by the page. */

const ROOT = fileURLToPath(new URL("../..", import.meta.url));
const CONTENT = join(ROOT, "content", "sql");
const PRIVATE = join(ROOT, "private", "grading", "sql");

type Option = { id: string; text: string };
type Activity = {
  id: string;
  type: string;
  options?: Option[];
  left?: Option[];
  right?: Option[];
};
type Key = {
  correct_option_id?: string;
  correct_option_ids?: string[];
  correct_matches?: Record<string, string>;
};

const json = (path: string) => JSON.parse(readFileSync(path, "utf8"));
const keys: Record<string, Key> = {};
const refs: Record<string, string> = {};
for (const file of readdirSync(PRIVATE)) {
  if (file.startsWith("lessons-"))
    for (const answers of Object.values(json(join(PRIVATE, file)).lessons))
      Object.assign(keys, answers);
  if (file.startsWith("exercise-reference"))
    for (const [id, ref] of Object.entries(json(join(PRIVATE, file)).exercises))
      refs[id] = (ref as { reference_sql: string }).reference_sql;
}

const lessons = [
  ...["04-bieu-thuc-va-ham", "05-hoan-thien-sql-basic"].map((c) => join("basic", c)),
  ...readdirSync(join(CONTENT, "intermediate"))
    .filter((c) => /^0\d-/.test(c))
    .map((c) => join("intermediate", c)),
].flatMap((chapter) =>
  readdirSync(join(CONTENT, chapter))
    .filter((folder) => /^\d\d-/.test(folder))
    .map((folder) => {
      const dir = join(CONTENT, chapter, folder);
      const md = readFileSync(join(dir, "lesson.md"), "utf8");
      const field = (name: string) => md.match(new RegExp(`^${name}: *(.+)$`, "m"))?.[1].trim();
      const replaces = field("replaces_legacy_id");
      return {
        id: field("id") as string,
        title: (field("title") as string).replace(/^["']|["']$/g, ""),
        unit: replaces && replaces !== "null" ? replaces : (field("id") as string),
        runnable: md.includes("```sql runnable"),
        quizzes: json(join(dir, "quizzes.json")).quizzes as Activity[],
        exercises: json(join(dir, "exercises.json")).exercises as Activity[],
      };
    }),
);

const progress = (page: Page) =>
  page.evaluate(() => JSON.parse(localStorage.getItem("sqlstepper.progress") ?? "{}"));

/** Picks the keyed answer in a choice card (radio, checkbox or matching rows). */
async function answer(card: Locator, activity: Activity) {
  const key = keys[activity.id];
  expect(key, activity.id).toBeDefined();
  if (activity.type === "matching") {
    const left = (activity.left ?? []).map((l) => l.id);
    const text = new Map((activity.right ?? []).map((r) => [r.id, r.text]));
    const order = (activity.right ?? []).map((r) => r.id);
    // Move each row's keyed item up into place with the arrow buttons.
    for (let i = 0; i < left.length; i++) {
      const want = key.correct_matches?.[left[i]] as string;
      for (let j = order.indexOf(want); j > i; j--) {
        await card
          .getByRole("button", { name: `Đưa “${text.get(want)}” lên`, exact: true })
          .click();
        [order[j - 1], order[j]] = [order[j], order[j - 1]];
      }
    }
    return;
  }
  const ids = key.correct_option_ids ?? [key.correct_option_id as string];
  for (const id of ids) {
    const option = (activity.options ?? []).find((o) => o.id === id) as Option;
    await card.locator("label").filter({ hasText: option.text }).first().click();
  }
}

for (const lesson of lessons) {
  test(`${lesson.unit} (${lesson.id}): learn, quiz and practice graded by the server`, async ({
    page,
  }) => {
    test.setTimeout(120_000);

    // Learn: the lesson's own page, and its SQL runs on PostgreSQL.
    await page.goto(`/#/lesson/${lesson.unit}/learn`);
    const content = page.locator('[data-content-system="v1"]');
    await expect(content).toBeVisible();
    await expect(page.locator("h1").first()).toContainText(lesson.title.slice(0, 20));
    if (lesson.runnable) {
      await content.getByRole("button", { name: "Chạy SQL", exact: true }).first().click();
      await expect(content.locator("table").first()).toBeVisible();
      await expect(content.getByRole("alert")).toHaveCount(0);
    }

    // Quiz: every question answered with its key, graded right by the server.
    await page.goto(`/#/lesson/${lesson.unit}/quiz`);
    const card = page.locator(".quiz-card");
    for (const quiz of lesson.quizzes) {
      await answer(card, quiz);
      await page.getByRole("button", { name: "Trả lời" }).click();
      await expect(card.locator(".result-note"), quiz.id).toContainText(/Đúng rồi|Chính xác/);
      await page.getByRole("button", { name: /Câu tiếp theo|Xem kết quả/ }).click();
    }
    await expect(card).toContainText(`Đúng ${lesson.quizzes.length}/${lesson.quizzes.length} câu`);
    expect((await progress(page)).done).toContain(`${lesson.unit}/quiz`);

    // Practice: opens after the quiz; one exercise at a time, each graded by the server.
    await page.goto(`/#/lesson/${lesson.unit}/practice`);
    await expect(page.locator('[data-content-block="exercise"]')).toHaveCount(
      lesson.exercises.length,
    );
    const shown = page.locator('[data-content-block="exercise"]:visible');
    let wrongTried = false;
    for (const [i, exercise] of lesson.exercises.entries()) {
      await expect(shown).toHaveAttribute("aria-labelledby", `${exercise.id}-title`);
      if (!exercise.type.startsWith("sql_"))
        await expect(shown).toHaveAttribute("data-exercise-type", exercise.type);
      if (exercise.type.startsWith("sql_")) {
        const editor = shown.locator(".cm-content");
        if (!wrongTried) {
          // A wrong result first: not accepted, and no way on.
          await editor.click();
          await page.keyboard.press("ControlOrMeta+a");
          await page.keyboard.insertText("SELECT 1 AS x;");
          await shown.getByRole("button", { name: /Submit/ }).click();
          await expect(shown.locator("output")).not.toContainText("PASS");
          await expect(shown.getByRole("button", { name: /^Next$/ })).toHaveCount(0);
          wrongTried = true;
        }
        await editor.click();
        await page.keyboard.press("ControlOrMeta+a");
        await page.keyboard.insertText(refs[exercise.id]);
      } else {
        await answer(shown, exercise);
      }
      const sqlPractice = exercise.type.startsWith("sql_");
      await shown.getByRole("button", { name: sqlPractice ? /Submit/ : /Nộp bài/ }).click();
      await expect(shown.locator("output"), exercise.id).toContainText(
        sqlPractice ? "Matches expected output." : "Chính xác",
      );
      const last = i === lesson.exercises.length - 1;
      const nextLabel = sqlPractice
        ? last
          ? /View summary/
          : /^Next$/
        : last
          ? /Xem kết quả/
          : /Tiếp tục/;
      await shown.getByRole("button", { name: nextLabel }).click();
    }
    await expect(page.getByText("Hoàn thành phần thực hành!")).toBeVisible();
    const done = (await progress(page)).done as string[];
    // Each exercise is kept by its ID, so reordering a Practice never moves it.
    for (const exercise of lesson.exercises)
      expect(done).toContain(`${lesson.unit}/practice-${exercise.id}`);
    expect(done).toContain(`${lesson.unit}/practice`);
  });
}
