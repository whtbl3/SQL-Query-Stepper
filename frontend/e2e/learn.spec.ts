import { type Page, expect, test } from "@playwright/test";

/** The learning screens of spec 040 (revision 2), from a fresh browser. */
async function fresh(page: Page, hash = "#/") {
  await page.goto("/");
  await page.evaluate(() => localStorage.removeItem("sqlstepper.progress"));
  await page.goto(`/${hash}`);
  await page.reload();
}

async function typeQuery(page: Page, sql: string) {
  await page.locator(".cm-content").click();
  await page.keyboard.press("ControlOrMeta+a");
  await page.keyboard.type(sql);
}

test("Home lists the three courses and offers Basic on a fresh start", async ({ page }) => {
  await fresh(page);
  await expect(page.getByRole("heading", { name: "Learn SQL one clause at a time" })).toBeVisible();
  const cards = page.locator(".course-card");
  await expect(cards).toHaveCount(3);
  await expect(cards.nth(0)).toContainText("Basic");
  await expect(cards.nth(0)).toContainText("50 lessons in 6 sections");
  await expect(cards.nth(0)).toContainText("0 of 50 done");
  await expect(cards.nth(2)).toContainText("50 lessons in 8 sections");
  await page.getByRole("link", { name: "Open the Basic course" }).click();
  await expect(page.getByRole("heading", { name: "Basic", level: 1 })).toBeVisible();
});

test("the outline shows every section and lesson with its state, and filters by type", async ({
  page,
}) => {
  await fresh(page, "#/course/basic");
  await expect(page.locator(".section-card")).toHaveCount(6);
  await expect(page.locator(".lesson-row")).toHaveCount(50);
  const first = page.locator(".lesson-row").first();
  await expect(first).toHaveClass(/is-current/);
  await expect(first).toContainText("Start here");
  await expect(page.locator(".lesson-row", { hasText: "Database là gì?" })).toContainText("01");
  await expect(page.locator(".lesson-row", { hasText: "Các bảng dữ liệu" })).toContainText(
    "Next up",
  );
  await expect(page.locator(".lesson-row", { hasText: "Kiểu dữ liệu" })).toContainText(
    "No content yet",
  );
  await expect(page.locator(".lesson-row", { hasText: "không chạy" })).toContainText("Not started");

  await page.locator(".segmented label", { hasText: "Quizzes" }).click();
  await expect(page.locator(".lesson-row")).toHaveCount(5);
  await expect(page.locator(".lesson-row").first()).toContainText("Quiz: SELECT & WHERE");
  await page.locator(".segmented label", { hasText: "Practice" }).click();
  await expect(page.locator(".lesson-row", { hasText: "Tìm dữ liệu NULL" })).toHaveCount(1);
});

test("the knowledge map puts lessons on their clause and marks the next one", async ({ page }) => {
  await fresh(page, "#/lesson/basic-09");
  await page.goto("/#/course/basic/map");
  const where = page.locator(".station", {
    has: page.locator(".station-name", { hasText: "WHERE" }),
  });
  await expect(where.locator(".map-chip")).toHaveCount(5);
  await expect(where.locator(".map-chip.is-current")).toContainText("không chạy");
  await expect(where.locator(".map-chip.is-current")).toContainText("Continue here");
  await expect(page.locator(".map-chip.is-next")).toContainText("Biểu thức và Alias");
  await expect(page.locator(".map-chip", { hasText: "Lọc dữ liệu với WHERE" })).toHaveClass(
    /is-no-content/,
  );
  await page.goto("/#/course/advanced/map");
  await expect(page.getByRole("heading", { name: "Beyond SELECT" })).toBeVisible();
});

test("a lesson example runs in the Stepper beside the text", async ({ page }) => {
  await fresh(page, "#/lesson/basic-09");
  await expect(page.locator(".lesson-meta")).toContainText("9 of 50");
  await page.getByRole("button", { name: "Run in Stepper" }).first().click();
  await expect(page.locator(".lesson-stepper .result")).toBeVisible();
  await page.locator(".lesson-stepper").getByRole("button", { name: "Next step" }).click();
  await expect(page.locator(".lesson-stepper .player")).toContainText("2 / 3");
  // The self-check question explains a wrong answer.
  await page.getByText("Every customer not in Hanoi, including those with no city").click();
  await page.getByRole("button", { name: "Check answer" }).click();
  await expect(page.locator(".result-note")).toContainText("Not quite");
  await page.getByRole("button", { name: "Mark as done" }).click();
  await expect(page.locator(".lesson-meta")).toContainText("Done");
});

test("a wrong practice answer says what differs; a right one is done and counted", async ({
  page,
}) => {
  await fresh(page, "#/lesson/basic-15");
  await page.getByRole("button", { name: "Check my query" }).click();
  const note = page.locator(".result-note");
  await expect(note).toContainText("Other rows");
  await expect(note).toContainText("1 row of the answer is missing from yours.");
  await expect(note).toContainText("Hint:");
  await expect(page.locator(".lesson-stepper .result")).toBeVisible();

  await typeQuery(page, "SELECT name FROM customers WHERE city <> 'Hanoi' OR city IS NULL");
  await page.getByRole("button", { name: "Check my query" }).click();
  await expect(note).toContainText("Correct");
  await expect(page.locator(".lesson-meta")).toContainText("Done");

  await page.getByRole("link", { name: "Basic", exact: true }).click();
  await expect(page.locator(".course-progress")).toContainText("1 of 50 lessons done");
  await expect(page.locator(".lesson-row", { hasText: "Tìm dữ liệu NULL" })).toContainText("Done");
  await expect(page.locator(".lesson-row.is-current")).toContainText("Sắp xếp với ORDER BY");
});

test("a query error is the Stepper's own and counts for nothing", async ({ page }) => {
  await fresh(page, "#/lesson/basic-15");
  await typeQuery(page, "DELETE FROM customers");
  await page.getByRole("button", { name: "Check my query" }).click();
  await expect(page.getByRole("alert").filter({ hasText: "Your query did not run" })).toContainText(
    "Only SELECT",
  );
  await expect(page.locator(".lesson-meta")).not.toContainText("Done");
});

test("Continue goes back to the lesson opened last", async ({ page }) => {
  await fresh(page, "#/lesson/basic-15");
  await page.goto("/#/");
  await expect(page.getByRole("heading", { name: "Thực hành: Tìm dữ liệu NULL" })).toBeVisible();
  await page.getByRole("link", { name: "Continue lesson" }).click();
  await expect(page).toHaveURL(/#\/lesson\/basic-15$/);
});

test("a lesson without content says so and invents nothing", async ({ page }) => {
  await fresh(page, "#/lesson/basic-01");
  await expect(page.getByRole("heading", { name: "No content yet" })).toBeVisible();
  await expect(page.locator(".lesson-stepper")).toHaveCount(1);
  await expect(page.locator(".lesson-body")).toHaveCount(0);
});

test("an Advanced lesson has no Stepper and practice is not available yet", async ({ page }) => {
  await fresh(page, "#/lesson/advanced-25");
  await expect(page.locator(".lesson-stepper")).toHaveCount(0);
  await expect(page.locator(".empty-note")).toContainText("Practice is not available yet");
});

test("the sandbox links back to the courses", async ({ page }) => {
  await page.goto("/sandbox");
  await expect(page.getByRole("heading", { name: "SQL Query Stepper" })).toBeVisible();
  await page.getByRole("link", { name: "Courses" }).click();
  await expect(page.locator(".course-card")).toHaveCount(3);
});

test("links switch screens in the page, without a reload, and Back returns", async ({ page }) => {
  await fresh(page, "#/lesson/basic-01");
  await page.evaluate(() => {
    (window as unknown as { stayed: boolean }).stayed = true;
  });
  await page.getByRole("link", { name: /^Next:/ }).click();
  await expect(page.getByRole("heading", { level: 1 })).toContainText("Các bảng dữ liệu");
  await page.locator(".crumbs a").click();
  await expect(page.getByRole("heading", { name: "Basic", level: 1 })).toBeVisible();
  await page.getByRole("link", { name: "Knowledge map" }).click();
  await expect(page.locator(".station")).toHaveCount(10);
  await page.goBack();
  await expect(page.locator(".lesson-row")).toHaveCount(50);
  expect(await page.evaluate(() => (window as unknown as { stayed?: boolean }).stayed)).toBe(true);
  // Beside a lesson there is one bar: the Stepper's own is not shown.
  await page.goto("/#/lesson/basic-09");
  await expect(page.locator(".lesson-stepper .topbar")).toHaveCount(0);
  await expect(page.locator(".lesson-stepper .welcome")).toHaveCount(0);
});

test("screens keep switching when scrollTo returns a Promise, as in newer Chrome", async ({
  page,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.addInitScript(() => {
    const scroll = window.scrollTo.bind(window);
    window.scrollTo = ((...args: Parameters<typeof window.scrollTo>) => {
      scroll(...args);
      return Promise.resolve();
    }) as typeof window.scrollTo;
  });
  await fresh(page, "#/lesson/basic-01");
  await page.getByRole("link", { name: /^Next:/ }).click();
  await page.getByRole("link", { name: /^Next:/ }).click();
  await expect(page.getByRole("heading", { level: 1 })).toContainText("Kiểu dữ liệu");
  await page.locator(".crumbs a").click();
  await expect(page.getByRole("heading", { name: "Basic", level: 1 })).toBeVisible();
  await page.getByRole("link", { name: "Courses", exact: true }).click();
  await expect(page.locator(".course-card")).toHaveCount(3);
  expect(errors).toEqual([]);
});
