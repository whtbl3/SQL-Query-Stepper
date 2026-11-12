import fs from "node:fs";
import path from "node:path";
import { expect, test } from "@playwright/test";

/** The practice opens once its quiz is answered or skipped: mark the quiz skipped. */
async function quizSkipped(page: import("@playwright/test").Page, lesson: string) {
  await page.evaluate((key) => {
    const raw = localStorage.getItem("sqlstepper.progress");
    const progress = raw ? JSON.parse(raw) : { v: 2, done: [], skipped: [], last: null };
    if (!progress.skipped.includes(key)) progress.skipped.push(key);
    localStorage.setItem("sqlstepper.progress", JSON.stringify(progress));
  }, `${lesson}/quiz`);
}

test("Lesson 04: the lesson is in order, runs on PostgreSQL, and quiz and coding practice are graded by the server", async ({
  page,
}) => {
  // No fixtures: the real backend, the real seeded PostgreSQL and the private answer keys.
  await page.goto("/#/course/basic");
  await expect(page.getByText("sql-pilot")).toHaveCount(0);
  await expect(page.locator(".lesson-row").nth(3)).toContainText("SELECT và FROM");
  await page.locator(".lesson-row").nth(3).click();
  await expect(page).toHaveURL(/#\/lesson\/basic-04/);
  const content = page.locator('[data-content-system="v1"]');
  await expect(content.locator(".sx-keyword").first()).toBeVisible();
  await expect(content).not.toContainText("Not graded");
  await content.getByRole("button", { name: "Run SQL", exact: true }).first().click();
  await expect(content.locator("table").first()).toBeVisible();

  await page.goto("/#/lesson/basic-04/quiz");
  await page.locator(".quiz-card label").first().click();
  await page.getByRole("button", { name: "Answer", exact: true }).click();
  // The verdict and explanation come from the server's private key, never from the page.
  await expect(page.locator(".quiz-card")).toContainText(/Correct|Not quite/);
  await expect(page.locator(".quiz-card")).not.toContainText("could be graded automatically");

  await page.goto("/#/lesson/basic-04/practice");
  // The practice opens once its quiz is answered or skipped (the gate says so first).
  await expect(page.getByText("Finish the quiz first")).toBeVisible();
  await quizSkipped(page, "basic-04");
  await page.reload();
  const exercise = page.locator('[data-content-block="exercise"]').first();
  await exercise.locator(".cm-content").click();
  await page.keyboard.press("ControlOrMeta+a");
  await page.keyboard.type("SELECT customer_id, name FROM customers LIMIT 3");
  await exercise.getByRole("button", { name: /Submit/ }).click();
  await expect(exercise.locator("output")).toContainText("Wrong row count");
  await exercise.locator(".cm-content").click();
  await page.keyboard.press("ControlOrMeta+a");
  await page.keyboard.type("SELECT customer_id, name FROM customers");
  await exercise.getByRole("button", { name: /Submit/ }).click();
  await expect(exercise.locator("output")).toContainText("Matches expected output.");
  const saved = await page.evaluate(() => localStorage.getItem("sqlstepper.progress"));
  expect(saved).toContain("basic-04/practice-sql-basic-04-ex-01");
});

test("private grading cannot be fetched or found in production artifacts", async ({ request }) => {
  for (const url of [
    "/private/grading/sql/pilot.json",
    "/content/sql/curriculum.yaml",
    "/@fs/home/dev/projects/sql-visualizer/app/private/grading/sql/pilot.json",
  ]) {
    const response = await request.get(url);
    expect(await response.text()).not.toContain("CHALKLINE_PRIVATE_GRADING");
    expect(response.status()).toBeGreaterThanOrEqual(400);
  }
  const scan = (directory: string) => {
    for (const entry of fs.readdirSync(directory, { withFileTypes: true })) {
      const file = path.join(directory, entry.name);
      if (entry.isDirectory()) scan(file);
      else
        expect(fs.readFileSync(file).toString()).not.toMatch(
          /CHALKLINE_PRIVATE_GRADING|correct_option_ids|reference_sql/,
        );
    }
  };
  scan("dist");
});

test("Learning, Practice Data Modeling, Interviews and Sandbox keep their routes", async ({
  page,
}) => {
  for (const route of [
    "/#/course/basic",
    "/#/practice/modeling",
    "/#/practice/interviews",
    "/sandbox",
  ]) {
    await page.goto(route);
    await expect(page.locator(route === "/sandbox" ? ".app" : "main")).toBeVisible();
    await expect(page.getByText("Something went wrong", { exact: true })).toHaveCount(0);
  }
});
