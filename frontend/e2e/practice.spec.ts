import { expect, test } from "@playwright/test";

test.use({ storageState: { cookies: [], origins: [] } });

test("Practice is an app page: open it from the nav, filter, search and open an exercise on its own page", async ({
  page,
}) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  const practiceNav = page.getByRole("navigation", { name: "Practice", exact: true });
  await practiceNav.getByRole("link", { name: "Data modeling", exact: true }).click();
  await expect(page).toHaveURL(/#\/practice\/modeling$/);
  await expect(page).toHaveTitle("Chalkline | Data modeling");
  await expect(practiceNav.getByRole("link", { name: "Data modeling" })).toHaveAttribute(
    "aria-current",
    "page",
  );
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

test("Interviews: a filterable library, real SQL, a kept draft and a passed mark", async ({
  page,
}) => {
  // A pass is progress, kept only for someone signed in (2026-11-13).
  await page.request.post("/api/session", { data: { name: "admin", password: "admin" } });
  await page.addInitScript(() => {
    localStorage.setItem("chalkline.interviews.sql.paid-revenue", "SELECT 1");
  });
  await page.goto("/#/practice/interviews");
  const library = await (await page.request.get("/api/interviews")).json();
  const topics = library.cases.map((entry: {topic: string}) => entry.topic);
  const total = topics.length;
  const rows = page.locator(".iv-rows tr");
  const paging = page.getByRole("navigation", { name: "Change result page", exact: true });
  const range = page.locator(".iv-pagination-footer output");
  const status = page.getByRole("group", { name: "Status", exact: true });
  await expect(status.getByRole("button", { name: "All", exact: true })).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  await expect(status.getByRole("button", { name: `To do ${total - 1}`, exact: true })).toBeVisible();
  await expect(paging).toBeInViewport();
  const perPage = await rows.count();
  expect(perPage).toBeGreaterThan(0);
  expect(perPage).toBeLessThan(15);
  await expect(range).toHaveText(`1–${perPage} / ${total} problems`);
  await expect(paging.getByRole("button", { name: "Previous page" })).toBeDisabled();
  const lastPage = Math.ceil(total / perPage);
  const lastPageOffset = (lastPage - 1) * perPage;
  await paging.getByRole("button", { name: `Page ${lastPage}`, exact: true }).click();
  await expect(
    paging.getByRole("button", { name: `Page ${lastPage}`, exact: true }),
  ).toHaveAttribute("aria-current", "page");
  await expect(rows).toHaveCount(total - lastPageOffset);
  await expect(range).toHaveText(`${lastPageOffset + 1}–${total} / ${total} problems`);
  await expect(paging.getByRole("button", { name: "Next page" })).toBeDisabled();
  await status.getByRole("button", { name: "In progress 1", exact: true }).click();
  await expect(rows).toHaveCount(1);
  await expect(rows.first()).toHaveAttribute("data-status", "started");
  await expect(rows.getByRole("link")).toHaveAttribute("href", /paid-revenue$/);
  await status.getByRole("button", { name: `To do ${total - 1}`, exact: true }).click();
  await expect(rows.locator(".iv-state[data-status='todo']")).toHaveCount(perPage);
  await status.getByRole("button", { name: "All", exact: true }).click();
  await page.getByRole("button", { name: "Topics", exact: true }).click();
  const pageOverflow = await page.evaluate(
    () => document.documentElement.scrollHeight - innerHeight,
  );
  expect(pageOverflow).toBeLessThanOrEqual(0);
  await page.locator(".filter-options").getByText("Joins", { exact: true }).click();
  await expect(rows).toHaveCount(topics.filter((topic: string) => topic === "Joins").length);
  await expect(rows.first().locator(".iv-topic-cell")).toHaveText("Joins");
  await expect(paging).toHaveCount(0);
  await page.getByRole("button", { name: "Joins", exact: true }).click();
  await page.getByRole("button", { name: "Reset", exact: true }).click();
  await page.keyboard.press("Escape");
  await expect(rows).toHaveCount(perPage);
  await expect(range).toHaveText(`1–${perPage} / ${total} problems`);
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
  await page.getByRole("searchbox").fill("Second distinct pay level");
  await expect(page.locator(".iv-rows tr[data-status='solved']")).toHaveCount(1);
  await page.getByRole("searchbox").fill("");
  await status.getByRole("button", { name: "Solved 1", exact: true }).click();
  await expect(rows).toHaveCount(1);
  await rows.getByRole("link").click();
  await expect(page).toHaveURL(/\/second-salary$/);
});

test("Interview: a missing problem and the small-screen layout", async ({ page }) => {
  await page.goto("/#/practice/interviews/missing");
  await expect(page.getByRole("heading", { name: "Problem not found." })).toBeVisible();
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/#/practice/interviews/second-salary");
  await expect(page.locator(".iv-unit .cm-content")).toBeVisible();
  const menu = page.getByRole("button", { name: "Menu", exact: true });
  await expect(menu).toBeVisible();
  expect(await menu.evaluate((button) => button.getBoundingClientRect().left)).toBe(0);
  const language = page.getByRole("group", { name: "Content language" });
  const navigation = page.getByRole("dialog", { name: "Main navigation" });
  for (const [code, closeName] of [
    ["VI", "Thu gọn menu"],
    ["EN", "Collapse menu"],
  ]) {
    await language.getByRole("button", { name: code, exact: true }).click();
    await menu.click();
    const close = navigation.getByRole("button", { name: closeName, exact: true });
    await expect(close).toHaveText("");
    await expect(close.locator("svg")).toBeVisible();
    await close.click();
    await expect(navigation).toBeHidden();
    await expect(menu).toBeFocused();
  }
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
