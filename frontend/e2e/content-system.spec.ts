import fs from "node:fs";
import path from "node:path";
import { expect, test } from "@playwright/test";

test("pilot is discovered in Learning, activities keep position, PostgreSQL adapter uses the API fixture, and progress persists", async ({
  page,
}) => {
  // UI wiring fixture only; real PostgreSQL execution lives in test_pg_live.py.
  await page.route("**/api/sql/execute", async (route) => {
    expect(route.request().postDataJSON().lesson_id).toBe("sql-pilot-select");
    await route.fulfill({
      json: {
        engine: "postgresql",
        status: "success",
        columns: ["name"],
        rows: [["API fixture"]],
        truncated: false,
      },
    });
  });
  await page.goto("/#/course/basic");
  await page.getByRole("link", { name: /SELECT — chọn cột/ }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("SELECT — chọn cột");
  const content = page.locator('[data-content-system="v1"]');
  await expect(content).toContainText("PostgreSQL · Chỉ đọc · Chưa chấm tự động.");
  await expect(content.locator(".sx-keyword").first()).toHaveText("SELECT");
  const blocks = await content
    .locator("[data-content-block]")
    .evaluateAll((elements) => elements.map((e) => e.getAttribute("data-content-block")));
  expect(blocks).toEqual(["exercise", "quiz"]);
  await content.getByRole("button", { name: "Chạy SQL", exact: true }).first().click();
  await expect(content).toContainText("API fixture");
  const quiz = content.locator('[data-content-block="quiz"]');
  await quiz.getByRole("radio", { name: "Chọn cột" }).check();
  await quiz.getByRole("button", { name: "Gửi câu trả lời" }).click();
  await expect(quiz.getByRole("status")).toContainText("chưa xác định đúng/sai");
  await content
    .locator('[data-content-block="exercise"]')
    .getByRole("button", { name: "Gửi bài (chưa chấm tự động)" })
    .click();
  await expect(content.locator('[data-content-block="exercise"] output').last()).toContainText(
    "Chưa có grading backend",
  );
  await page.getByRole("link", { name: /Đã đọc bài học/ }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("WHERE — lọc dòng");
  await expect(page.getByLabel("Schema liên quan")).not.toContainText("customers");
  const saved = await page.evaluate(() => localStorage.getItem("sqlstepper.progress"));
  expect(saved).toContain("sql-pilot-select/learn");
  expect(saved).not.toContain("sql-ex-select");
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
