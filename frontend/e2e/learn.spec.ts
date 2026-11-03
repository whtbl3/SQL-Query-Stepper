import { type Page, expect, test } from "@playwright/test";

/** The learning screens of spec 040, from a fresh browser (no stored progress). */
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

test("the app opens on the knowledge map with every topic on its clause", async ({ page }) => {
  await fresh(page);
  await expect(page.getByRole("heading", { name: "Knowledge map" })).toBeVisible();
  const stations = page.locator(".station-name");
  await expect(stations).toHaveText([
    "FROM",
    "JOIN",
    "WHERE",
    "GROUP BY",
    "HAVING",
    "WINDOW",
    "SELECT",
    "DISTINCT",
    "ORDER BY",
    "LIMIT",
  ]);
  const where = page.locator(".station", {
    has: page.locator(".station-name", { hasText: "WHERE" }),
  });
  await expect(where.locator(".plate", { hasText: "WHERE and NULL" })).toContainText("Not started");
  await expect(page.locator(".plate", { hasText: "JOIN" }).first()).toContainText("No content yet");
  await expect(page.locator(".beyond-row")).toHaveCount(10);
  await expect(page.getByRole("link", { name: /^Continue:/ })).toHaveCount(0);
});

test("picking a topic shows what it needs and what comes next", async ({ page }) => {
  await fresh(page);
  await page.locator(".plate", { hasText: "WHERE and NULL" }).click();
  await expect(page).toHaveURL(/#\/map\/where-null$/);
  const panel = page.getByRole("complementary", { name: "Topic: WHERE and NULL" });
  await expect(panel).toContainText("Not learned yet: SELECT and columns. You can still start.");
  await expect(page.locator(".plate.rel-needed")).toHaveText(/SELECT and columns/);
  await expect(page.locator(".plate.rel-next", { hasText: "HAVING" })).toHaveCount(1);
  await panel.getByRole("link", { name: "Start" }).click();
  await expect(page).toHaveURL(/#\/learn\/where-null\/0$/);
});

test("a theory example runs in the Stepper beside the lesson", async ({ page }) => {
  await fresh(page, "#/learn/where-null/0");
  await expect(page.getByRole("heading", { name: "WHERE and NULL", level: 1 })).toBeVisible();
  await page.getByRole("button", { name: "Run in Stepper" }).first().click();
  await expect(page.locator(".lesson-stepper .result")).toBeVisible();
  await expect(page.locator(".lesson-stepper .pipeline")).toContainText("WHERE");
  // The Stepper's own controls work as in the sandbox.
  await page.locator(".lesson-stepper").getByRole("button", { name: "Next step" }).click();
  await expect(page.locator(".lesson-stepper .player")).toContainText("2 / 3");
});

test("a wrong answer says what differs and a fixed one is marked done", async ({ page }) => {
  await fresh(page, "#/learn/where-null/2");
  await page.getByRole("button", { name: "Check my query" }).click();
  const note = page.locator(".result-note");
  await expect(note).toContainText("Other rows");
  await expect(note).toContainText("1 row of the answer is missing from yours.");
  await expect(note).toContainText("Hint:");
  await expect(page.locator(".lesson-stepper .result")).toBeVisible();

  await typeQuery(page, "SELECT name FROM customers WHERE city <> 'Hanoi' OR city IS NULL");
  await page.getByRole("button", { name: "Check my query" }).click();
  await expect(note).toContainText("Correct");
  await expect(page.locator(".part-strip a.done")).toContainText("3 Practice");
});

test("a query error is the Stepper's own and counts for nothing", async ({ page }) => {
  await fresh(page, "#/learn/where-null/2");
  await typeQuery(page, "DELETE FROM customers");
  await page.getByRole("button", { name: "Check my query" }).click();
  await expect(page.getByRole("alert").filter({ hasText: "Your query did not run" })).toContainText(
    "Only SELECT",
  );
  await expect(page.locator(".part-strip a.done")).toHaveCount(0);
});

test("a wrong quiz answer explains itself; the right one is done", async ({ page }) => {
  await fresh(page, "#/learn/where-null/1");
  await page.getByText("Every customer not in Hanoi, including those with no city").click();
  await page.getByRole("button", { name: "Check answer" }).click();
  await expect(page.locator(".result-note")).toContainText("Not quite");
  await expect(page.locator(".result-note")).toContainText("NULL <> 'Hanoi' is NULL");
  await page.getByText("Every customer whose city is known and is not Hanoi").click();
  await page.getByRole("button", { name: "Check answer" }).click();
  await expect(page.locator(".result-note")).toContainText("Correct");
  await expect(page.locator(".part-strip a.done")).toContainText("2 Quiz");
});

test("continue goes back to the part left, and a learned topic counts", async ({ page }) => {
  await fresh(page, "#/learn/where-null/1");
  await page.getByRole("link", { name: "Knowledge map" }).first().click();
  await page.getByRole("link", { name: "Continue: WHERE and NULL" }).click();
  await expect(page).toHaveURL(/#\/learn\/where-null\/1$/);

  // Theory is done by moving on; then the quiz and the practice.
  await page.goto("/#/learn/where-null/0");
  await page.getByRole("link", { name: "Next: Quiz" }).click();
  await page.getByText("Every customer whose city is known and is not Hanoi").click();
  await page.getByRole("button", { name: "Check answer" }).click();
  await page.getByRole("link", { name: "Next: Practice" }).click();
  await typeQuery(page, "SELECT name FROM customers WHERE city IS DISTINCT FROM 'Hanoi'");
  await page.getByRole("button", { name: "Check my query" }).click();
  await expect(page.locator(".result-note")).toContainText("Correct");

  await page.getByRole("link", { name: "Back to the map" }).click();
  await expect(page.locator(".plate", { hasText: "WHERE and NULL" })).toContainText("Learned");
  await expect(page.locator(".choice label", { hasText: "Basic" })).toContainText("1/7");
  await expect(page.getByRole("link", { name: /^Continue:/ })).toHaveCount(0);
});

test("a topic without content says so and makes nothing up", async ({ page }) => {
  await fresh(page, "#/learn/joins/0");
  await expect(page.getByRole("heading", { name: "No content yet" })).toBeVisible();
  await expect(page.locator(".lesson-stepper")).toHaveCount(0);
});

test("an Advanced topic says practice is not available yet", async ({ page }) => {
  await fresh(page, "#/map/transactions");
  const panel = page.getByRole("complementary", { name: "Topic: Transactions" });
  await expect(panel).toContainText("Practice is not available yet");
  await expect(panel).toContainText("No content yet");
});

test("the sandbox links back to the map", async ({ page }) => {
  await page.goto("/sandbox");
  await expect(page.getByRole("heading", { name: "SQL Query Stepper" })).toBeVisible();
  await page.getByRole("link", { name: "Knowledge map" }).click();
  await expect(page.getByRole("heading", { name: "Knowledge map" })).toBeVisible();
});
