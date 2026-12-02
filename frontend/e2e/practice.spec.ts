import { expect, test } from "@playwright/test";

test.use({ storageState: { cookies: [], origins: [] } });

test("Practice is an app page: open it from the nav, filter, search and open an exercise on its own page", async ({
  page,
}) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await page.locator(".practice-nav summary").click();
  await page
    .getByRole("link", { name: /Data modeling/ })
    .first()
    .click();
  await expect(page).toHaveURL(/#\/practice\/modeling$/);
  await expect(page).toHaveTitle("Chalkline | Data modeling");
  await expect(page.locator(".practice-nav")).not.toHaveAttribute("open", "");
  await expect(page.getByRole("link", { name: "Chalkline, home" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Sign in" })).toBeVisible();
  const cards = page.locator(".practice-card");
  await expect(cards).toHaveCount(66);
  await expect(page.locator(".practice-count")).toHaveText("66 exercises");
  await page.getByRole("button", { name: /All levels/ }).click();
  await page.getByRole("radio", { name: "Hard" }).click({ force: true });
  await expect(cards).toHaveCount(20);
  await page.locator(".filter-trigger", { hasText: "Hard" }).click();
  await page.getByRole("button", { name: "Reset" }).click();
  await page.keyboard.press("Escape");
  await expect(cards).toHaveCount(66);
  // Cards read in English by default (2026-11-13); the search still finds the Vietnamese.
  await page.getByPlaceholder("Search exercises or topics…").fill("thương mại điện tử");
  await expect(cards.first()).toContainText("E-Commerce Star Schema");

  // Spec 052: an exercise has a page of its own, its brief beside its schema draft. Modeling
  // is Premium (spec 063): the shared account, which always has it, opens it.
  await page.request.post("/api/session", { data: { name: "admin", password: "admin" } });
  await cards.first().click();
  await expect(page).toHaveURL(/#\/practice\/modeling\/ecommerce-star$/);
  // The brief and its title are in English unless VI is picked.
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("E-Commerce Star Schema");
  await expect(page).toHaveTitle(/E-Commerce Star Schema/);
  await expect(page.getByRole("heading", { name: "Requirements" })).toBeVisible();
  const hint = page.locator(".mw-brief .exercise-hints details", { hasText: "Hint 1" });
  await hint.locator("summary").click();
  await expect(hint).toHaveAttribute("open", "");

  // The draft is a diagram: add tables, name and type columns on the card, set the key,
  // name a column for another table's key and it links itself.
  const work = page.locator(".mw");
  const table = (name: string) => work.locator(".mw-canvas .er-table", { hasText: name });
  const addTable = async (name: string) => {
    await work.getByRole("button", { name: "Add table" }).first().click();
    const field = work.getByLabel("Table name");
    await field.fill(name);
    await field.press("Enter");
  };
  await addTable("1bad");
  await expect(work.locator(".er-error")).toContainText("Use letters, digits and underscores only");
  await work.getByLabel("Table name").fill("dim_customers");
  await work.getByLabel("Table name").press("Enter");
  // "Add column" adds one at once, its name selected: type over it, with its type.
  await table("dim_customers").getByRole("button", { name: "+ Add column" }).click();
  await work.getByLabel("Column name").fill("customer_id int");
  await work.getByLabel("Column name").press("Enter");
  await work
    .getByRole("button", { name: "Primary key dim_customers.customer_id", exact: true })
    .click();
  await expect(
    work.getByRole("button", { name: "Primary key dim_customers.customer_id", exact: true }),
  ).toHaveAttribute("aria-pressed", "true");
  await expect(
    work.getByRole("button", { name: /Type of dim_customers.customer_id: int/ }),
  ).toBeVisible();
  await addTable("fact_orders");
  await table("fact_orders").getByRole("button", { name: "+ Add column" }).click();
  await work.getByLabel("Column name").fill("customer_id int");
  await work.getByLabel("Column name").press("Enter");
  await expect(work.locator(".mw-canvas .react-flow__edge")).toHaveCount(1);
  // Named for dim_customers' key, the column linked itself.
  await expect(work.locator(".mw-message")).toContainText(
    "Linked fact_orders.customer_id → dim_customers.customer_id",
  );

  await work.getByRole("button", { name: "Check" }).click();
  await expect(work.locator(".mw-results-head")).toContainText(/\d+\/\d+ passed/);
  const facts = work.locator(".modeling-report li", { hasText: "fact_orders" }).first();
  await expect(facts).toContainText("Missing");
  await expect(facts).toContainText("quantity");
  // The report reads in the brief's language and follows the switch without a new check.
  const lang = page.getByRole("group", { name: "Content language" });
  await lang.getByRole("button", { name: "EN" }).click();
  await expect(facts).toContainText("Central fact table recording order line items");
  await lang.getByRole("button", { name: "VI" }).click();
  await expect(facts).toContainText("Fact table trung tâm ghi các dòng đơn hàng");

  // The draft is kept in this browser.
  await page.reload();
  await expect(page.locator(".mw-canvas .er-table")).toHaveCount(2);
  await expect(page.locator(".mw-canvas .react-flow__edge")).toHaveCount(1);
  await page
    .getByRole("navigation", { name: "Breadcrumb" })
    .getByRole("link", { name: "Data modeling" })
    .click();
  await expect(page).toHaveURL(/#\/practice\/modeling$/);
});

test("a modeling exercise that does not exist says it was not found", async ({ page }) => {
  await page.goto("/#/practice/modeling/khong-co-bai-nay");
  await expect(page.getByRole("heading", { name: "Exercise not found." })).toBeVisible();
  await expect(page.getByRole("link", { name: "Back to the exercise library" })).toBeVisible();
});

test("Interviews: a tag-grouped library, real SQL, a kept draft and a passed mark", async ({
  page,
}) => {
  // A pass is progress, kept only for someone signed in (2026-11-13).
  await page.request.post("/api/session", { data: { name: "admin", password: "admin" } });
  await page.goto("/#/practice/interviews");
  const rows = page.locator(".iv-rows li");
  // The 16 committed cases and the 41 Chalkline originals (2026-11-27), in one list that
  // scrolls in its own box; a topic's name folds its rows away (2026-12-02).
  await expect(page.locator(".iv-solved-count")).toContainText("of 57");
  await expect(rows).toHaveCount(57);
  const firstTopic = page.locator(".iv-group-head h2 button").first();
  await firstTopic.click();
  await expect(firstTopic).toHaveAttribute("aria-expanded", "false");
  await expect(rows).not.toHaveCount(57);
  await firstTopic.click();
  await expect(rows).toHaveCount(57);
  await page.getByRole("searchbox").fill("salary");
  await expect(rows).toHaveCount(3);
  await page.getByRole("searchbox").fill("");
  await page.goto("/#/practice/interviews/second-salary");
  await expect(page.locator(".iv-unit")).toHaveAttribute("lang", "en");
  await expect(page.getByRole("button", { name: "Run SQL", exact: true })).toBeVisible();
  await page.getByRole("button", { name: "Show answer", exact: true }).click();
  await page.getByRole("button", { name: "Use in editor", exact: true }).click();
  const editor = page.locator(".iv-unit .cm-content");
  const sql = await editor.innerText();
  await page.getByRole("button", { name: "Submit", exact: true }).click();
  await expect(page.locator(".iv-verdict")).toHaveAttribute("data-grading-status", "correct");
  await expect(page.locator(".iv-verdict")).toContainText(/(\d+)\/\1 test cases passed/);
  // English only: no VI / EN switch (2026-11-12).
  await expect(page.locator(".iv-language")).toHaveCount(0);
  await page.reload();
  await expect(editor).toHaveText(sql);
  // Run checks the example case, as LeetCode's Run; the case shows your output, and its
  // head opens the query's steps instead of a second copy of the result (2026-12-02).
  await page.getByRole("button", { name: "Run SQL", exact: true }).click();
  await expect(page.locator(".iv-cases .result-count")).toHaveText("1/1 passed");
  await expect(page.getByRole("button", { name: "Your result", exact: true })).toHaveCount(0);
  await page.locator(".iv-cases").getByRole("button", { name: "View steps", exact: true }).click();
  await expect(page.getByRole("dialog")).toContainText("Query steps");
  await page.keyboard.press("Escape");
  // The engine's own plan, a tree of named steps (2026-12-02).
  await page.locator(".iv-cases").getByRole("button", { name: "Query plan", exact: true }).click();
  await expect(page.locator(".iv-plan-node").first()).toBeVisible();
  await page.keyboard.press("Escape");
  await page
    .getByRole("link", { name: /Library/ })
    .first()
    .click();
  // The library is paged and marks each problem's status (2026-12-02): find it, then its mark.
  await page.getByRole("searchbox").fill("Second distinct pay level");
  await expect(page.locator(".iv-rows li[data-status='solved']")).toHaveCount(1);
  await expect(page.locator(".iv-solved-count")).toContainText("1 of 57 solved");
});

test("Interview: a missing problem and the small-screen layout", async ({ page }) => {
  await page.goto("/#/practice/interviews/missing");
  await expect(page.getByRole("heading", { name: "Problem not found." })).toBeVisible();
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/#/practice/interviews/second-salary");
  await expect(page.locator(".iv-unit .cm-content")).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(391);
});

test("A modeling exercise opened directly shows its brief beside the diagram", async ({ page }) => {
  // Regression (2026-11-13): opened without a lesson first, the page lacked the lessons' CSS
  // for the resize bar, which then took the brief's column and left the brief 8px wide.
  // Modeling is Premium (spec 063): the shared account has it.
  await page.request.post("/api/session", { data: { name: "admin", password: "admin" } });
  await page.goto("/#/practice/modeling/ecommerce-star");
  const brief = page.locator(".mw-brief");
  await expect(brief).toContainText("star schema");
  expect((await brief.boundingBox())?.width ?? 0).toBeGreaterThan(250);
});
