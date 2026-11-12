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

test("Bài 04: the lesson is in order, runs on PostgreSQL, and quiz and coding practice are graded by the server", async ({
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
  await expect(content).not.toContainText("Chưa chấm tự động");
  await content.getByRole("button", { name: "Chạy SQL", exact: true }).first().click();
  await expect(content.locator("table").first()).toBeVisible();

  await page.goto("/#/lesson/basic-04/quiz");
  await page.locator(".quiz-card label").first().click();
  await page.getByRole("button", { name: "Trả lời", exact: true }).click();
  // The verdict and explanation come from the server's private key, never from the page.
  await expect(page.locator(".quiz-card")).toContainText(/Chính xác|Chưa đúng|Đúng|Sai/);
  await expect(page.locator(".quiz-card")).not.toContainText("Chưa có kết quả chấm tự động");

  await page.goto("/#/lesson/basic-04/practice");
  // The practice opens once its quiz is answered or skipped (the gate says so first).
  await expect(page.getByText("Làm xong quiz trước đã")).toBeVisible();
  await quizSkipped(page, "basic-04");
  await page.reload();
  const exercise = page.locator('[data-content-block="exercise"]').first();
  await exercise.locator(".cm-content").click();
  await page.keyboard.press("ControlOrMeta+a");
  await page.keyboard.type("SELECT customer_id, name FROM customers LIMIT 3");
  await exercise.getByRole("button", { name: /Submit/ }).click();
  await expect(exercise.locator("output")).toContainText("Số dòng chưa đúng");
  await exercise.locator(".cm-content").click();
  await page.keyboard.press("ControlOrMeta+a");
  await page.keyboard.type("SELECT customer_id, name FROM customers");
  await exercise.getByRole("button", { name: /Submit/ }).click();
  await expect(exercise.locator("output")).toContainText("Matches expected output.");
  const saved = await page.evaluate(() => localStorage.getItem("sqlstepper.progress"));
  expect(saved).toContain("basic-04/practice-sql-basic-04-ex-01");
});

test("Bài 05 Coding Practice: starter, expected output, run, errors, grading and completion", async ({
  page,
}) => {
  await page.goto("/#/lesson/basic-06/practice");
  // The practice opens once its quiz is answered or skipped (the gate says so first).
  await expect(page.getByText("Làm xong quiz trước đã")).toBeVisible();
  await quizSkipped(page, "basic-06");
  await page.reload();
  const exercise = page.locator('[data-content-block="exercise"]').first();
  const editor = exercise.locator(".cm-content");
  const setSql = async (sql: string) => {
    await editor.click();
    await page.keyboard.press("ControlOrMeta+a");
    await page.keyboard.type(sql);
  };
  await expect(page.locator('[data-content-block="exercise"]')).toHaveCount(5);
  // Context, a concrete task, and nothing wrong shown before anything is run.
  await expect(exercise).toContainText("Bối cảnh:");
  await expect(exercise).toContainText("Nhiệm vụ:");
  await expect(exercise).not.toContainText(/ORDER BY|LIMIT|DISTINCT/);
  await expect(exercise.getByRole("alert")).toHaveCount(0);
  await expect(editor).toContainText("SELECT customer_id, name, email");
  await expect(editor).toContainText("FROM customers;");
  // The Expected Output (rows, never the reference SQL) is shown.
  const expected = exercise.locator("[data-expected-output]");
  await expect(expected).toContainText("Kết quả mong đợi · 2 dòng");
  await expect(expected).toContainText("Alex Rivers");
  expect(await page.content()).not.toMatch(/reference_sql|expected_output/);

  // The starter runs as it is, and is not yet the answer.
  await exercise.getByRole("button", { name: "Run SQL", exact: true }).click();
  await expect(
    exercise
      .locator('.exercise-console [data-result-side="actual"], .exercise-console > .lesson-result')
      .locator("tbody tr"),
  ).toHaveCount(30);
  await expect(exercise.getByRole("alert")).toHaveCount(0);
  await exercise.getByRole("button", { name: /Submit/ }).click();
  await expect(exercise.locator("output")).toContainText("Số dòng chưa đúng");

  // A wrong column name: the learner's SQL, explained, with what to check.
  await setSql("SELECT customer_id, nme FROM customers WHERE name = 'Alex Rivers';");
  await exercise.getByRole("button", { name: "Run SQL", exact: true }).click();
  const alert = exercise.getByRole("alert");
  await expect(alert).toContainText("Lỗi trong câu SQL của bạn");
  await expect(alert).toContainText("Không có cột “nme”");
  await expect(alert).toContainText("Gợi ý kiểm tra");
  // A syntax slip is the learner's too, never a parser/system fault.
  await setSql("SELECT customer_id, name, email FROM customers WHERE");
  await exercise.getByRole("button", { name: "Run SQL", exact: true }).click();
  await expect(alert).toContainText("Lỗi trong câu SQL của bạn");
  await expect(alert).toContainText("Lỗi cú pháp SQL");
  await expect(alert).not.toContainText("Lỗi hệ thống");
  // Submitting it explains too, and does not complete the exercise.
  await exercise.getByRole("button", { name: /Submit/ }).click();
  await expect(exercise.locator("output")).toContainText("Truy vấn chưa chạy được");
  await expect(exercise).not.toContainText("Đã hoàn thành");
  // A wrong answer is fixed and sent again: there is no way on to the next exercise.
  await expect(exercise.getByRole("button", { name: /^Next$/ })).toHaveCount(0);

  // The right query: graded against the Expected Output, then recorded as done.
  await setSql("SELECT customer_id, name, email FROM customers WHERE name = 'Alex Rivers';");
  await exercise.getByRole("button", { name: "Run SQL", exact: true }).click();
  await expect(
    exercise
      .locator('.exercise-console [data-result-side="actual"], .exercise-console > .lesson-result')
      .locator("tbody tr"),
  ).toHaveCount(2);
  await exercise.getByRole("button", { name: /Submit/ }).click();
  await expect(exercise.locator("output")).toContainText("Matches expected output.");
  await expect(exercise).toContainText("Đã hoàn thành");
  const saved = await page.evaluate(() => localStorage.getItem("sqlstepper.progress"));
  expect(saved).toContain("basic-06/practice-sql-basic-05-ex-01");
  await expect(exercise.getByRole("button", { name: /^Next$/ })).toBeVisible();
  await page.reload();
  // Reload resumes at the first unsolved exercise without a navigation strip.
  await expect(page.locator(".exercise-deck-head")).toHaveCount(0);
  await expect(page.locator('[data-content-block="exercise"]').first()).toBeHidden();

  // Every exercise of the lesson can be solved with the lesson's own SQL: second one.
  const second = page.locator('[data-content-block="exercise"]').nth(1);
  await expect(second).toBeVisible();
  await second.locator(".cm-content").click();
  await page.keyboard.press("ControlOrMeta+a");
  await page.keyboard.type("SELECT product_id, unit_price FROM products WHERE unit_price > 40;");
  await second.getByRole("button", { name: /Submit/ }).click();
  await expect(second.locator("output")).toContainText("Matches expected output.");
  await expect(second).toContainText("Đã hoàn thành");
  await second.getByRole("button", { name: /^Next$/ }).click();

  // A backend or connection fault is not blamed on the learner's SQL.
  const third = page.locator('[data-content-block="exercise"]').nth(2);
  await expect(third).toBeVisible();
  await page.route("**/api/sql/execute", (route) => route.abort());
  await third.getByRole("button", { name: "Run SQL", exact: true }).click();
  await expect(third.getByRole("alert")).toContainText("Lỗi hệ thống, không phải lỗi SQL của bạn");
  await page.route("**/api/content/exercise/grade", (route) =>
    route.fulfill({
      status: 503,
      json: { error: { code: "RUNNER_UNAVAILABLE", message: "Không thể xác minh dataset." } },
    }),
  );
  await third.getByRole("button", { name: /Submit/ }).click();
  await expect(third.locator("output")).toContainText("Lỗi hệ thống, không phải lỗi SQL của bạn");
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
