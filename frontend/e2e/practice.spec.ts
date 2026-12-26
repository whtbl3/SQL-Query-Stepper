import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

test.use({ storageState: { cookies: [], origins: [] } });

async function signInShared(page: import("@playwright/test").Page) {
  const authState = JSON.parse(readFileSync("e2e/.auth.json", "utf-8"));
  await page.context().addCookies(authState.cookies);
}

test("Practice is an app page: open it from the nav, filter, search and open an exercise on its own page", async ({
  page,
}) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  const practiceNav = page.getByRole("navigation", { name: "Practice", exact: true });
  await practiceNav.getByRole("link", { name: "Data Modeling", exact: true }).click();
  await expect(page).toHaveURL(/#\/practice\/modeling$/);
  await expect(page).toHaveTitle("Chalkline | Data Modeling");
  await expect(practiceNav.getByRole("link", { name: "Data Modeling" })).toHaveAttribute(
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
  await signInShared(page);
  await cards.first().click();
  await expect(page).toHaveURL(/#\/practice\/modeling\/ecommerce-star$/);
  // The brief and its title are in English unless VI is picked.
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("E-Commerce Star Schema");
  await expect(page).toHaveTitle(/E-Commerce Star Schema/);
  await expect(page.locator(".sc-mod-stepper button")).toHaveCount(9);
  await page.locator(".sc-mod-stepper button").nth(2).click();
  await page.getByRole("button", { name: "Free design" }).click();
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
  await expect(work.locator(".mw-results-head")).toContainText(/\d+\/100/);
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
  await expect(page.locator(".sc-mod-stepper button").nth(2)).toHaveAttribute(
    "aria-current",
    "step",
  );
  await page.getByRole("button", { name: "Tự thiết kế" }).click();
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
  await signInShared(page);
  await page.addInitScript(() => {
    localStorage.setItem("chalkline.interviews.sql.paid-revenue", "SELECT 1");
  });
  await page.goto("/#/practice/interviews");
  const library = await (await page.request.get("/api/interviews")).json();
  const topics = library.cases.map((entry: { topic: string }) => entry.topic);
  const total = topics.length;
  const rows = page.locator(".iv-rows tr");
  const paging = page.getByRole("navigation", { name: "Change result page", exact: true });
  const range = page.locator(".iv-pagination-footer output");
  const status = page.getByRole("group", { name: "Status", exact: true });
  await expect(status.getByRole("button", { name: "All", exact: true })).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  await expect(
    status.getByRole("button", { name: `To do ${total - 1}`, exact: true }),
  ).toBeVisible();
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

test("SQL sample output explains the expected table in the selected content language", async ({
  page,
}) => {
  await page.goto("/#/practice/interviews/paid-revenue");
  const notes = page.locator(".exercise-task-panel > [data-expected-output] + .iv-output-explain");
  const language = page.getByRole("group", { name: "Content language" });
  await language.getByRole("button", { name: "EN", exact: true }).click();
  await expect(notes.getByRole("heading")).toHaveText("Sample output explained");
  await expect(notes.locator("code").filter({ hasText: /^status$/ })).toBeVisible();
  await expect(notes).toHaveAttribute("lang", "en");
  await language.getByRole("button", { name: "VI", exact: true }).click();
  await expect(notes.getByRole("heading")).toHaveText("Giải thích kết quả mẫu");
  await expect(notes).toContainText("Bỏ đơn 13 và 22");
  await expect(notes).toHaveAttribute("lang", "vi");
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
  await signInShared(page);
  await page.goto("/#/practice/modeling/ecommerce-star");
  await page.getByRole("button", { name: "Free design" }).click();
  const brief = page.locator(".mw-brief");
  await expect(brief).toContainText("star schema");
  expect((await brief.boundingBox())?.width ?? 0).toBeGreaterThan(250);
});

test("Data Modeling and ShopFlow share the current step and fact mapping", async ({ page }) => {
  await signInShared(page);
  await page.addInitScript(() => localStorage.setItem("chalkline.scenarioGuideSeen", "v1"));
  await page.goto("/#/practice/modeling/ecommerce-star");
  const step = page.locator(".sc-mod-stepper button");
  await page.locator(".sc-mod-panel .sys-option").first().click();
  await step.nth(1).click();
  await expect(page.locator("input[name=grain]")).toHaveCount(0);
  await page.getByRole("button", { name: "Add table", exact: true }).click();
  await page.locator("input[name=grain]").first().check();
  const field = (name: string) =>
    page.locator(`.er-inspect[aria-label="fact_order_items.${name}"]`);
  await expect(page.locator(".grain-example tbody tr")).toHaveCount(2);
  await expect(page.locator(".grain-example")).toContainText("KEYBOARD-11");
  await field("product_sku").click();
  await expect(page.locator(".sc-origin")).toContainText("master_products.product_sku");
  await expect(page.locator(".sc-origin")).toContainText("MOUSE-10");
  await field("line_no").click();
  await expect(page.locator(".sc-origin")).toContainText("oltp_order_items.line_no");
  await page.locator("input[name=line-key]").last().check();
  await expect(field("order_item_id")).toBeVisible();
  await expect(field("line_no")).toHaveCount(0);
  await page.locator("input[name=line-key]").first().check();
  await page.locator(".grain-sku input").uncheck();
  await expect(field("product_sku")).toHaveCount(0);
  await page.locator(".grain-sku input").check();
  await page.getByRole("tab", { name: "SQL DDL" }).click();
  await expect(page.locator(".sc-mod-ddl-scroll")).toContainText("PRIMARY KEY (order_id, line_no)");
  await page.getByRole("tab", { name: /ER Canvas/ }).click();
  await step.nth(2).click();
  await page.locator(".mc-metrics button").nth(1).click();
  await page.locator(".mc-measures > .btn").click();
  await expect(field("net_revenue")).toBeVisible();
  await page.goto("/#/practice/scenarios/ecommerce-platform");
  await page.locator(".sc-stage-btn").nth(1).click();
  await expect(step.nth(2)).toHaveAttribute("aria-current", "step");
  await expect(field("net_revenue")).toBeVisible();
  await expect(field("line_no")).toBeVisible();
  await step.nth(7).click();
  await page.goto("/#/practice/modeling/ecommerce-star");
  await expect(page.locator(".modeling-head")).toBeVisible();
  await expect(step.nth(7)).toHaveAttribute("aria-current", "step");
  await page.locator(".sc-design-handoff button").click();
  await expect(page.locator(".flow-network [role=tab]").last()).toHaveAttribute(
    "aria-selected",
    "true",
  );
});

test("ShopFlow builds a warehouse from source fields and a design decision", async ({ page }) => {
  await page.goto("/#/practice/scenarios/ecommerce-platform");
  for (const choice of [1, 0, 1, 0, 0]) {
    await page.locator(".flow-answers button").nth(choice).click();
    await page.locator(".flow-inspector footer .btn-primary").click();
  }
  await expect(page.locator(".flow-position")).toContainText("100/100");
  await page.locator(".flow-inspector footer .btn-primary").click();
  const step = (n: number) =>
    page
      .locator(".sc-mod-stepper button")
      .nth(n - 1)
      .click();
  const target = (name: string) =>
    page
      .locator(".sc-column-options label")
      .filter({ has: page.locator("code", { hasText: new RegExp(`^${name}$`) }) })
      .locator("input")
      .check();
  const dim = (name: string) => page.locator(".sc-table-picker button", { hasText: name }).click();
  const addDim = async (name: string) => {
    await dim("Add table");
    await page.locator(".sc-feed-options button", { hasText: name }).click();
  };
  await expect(page.locator(".sc-mod-canvas-body .react-flow__edge")).toHaveCount(1);
  await page.locator(".sc-mod-panel .sys-option").first().click();
  await page.locator(".sc-work-foot .btn-primary").click();
  await page.getByRole("button", { name: "Add table", exact: true }).click();
  await page.getByLabel("One row per order line").check();
  await step(3);
  await page.locator(".mc-measures > .btn").click();
  await page.locator(".mc-metrics button").nth(1).click();
  await page.locator(".mc-measures > .btn").click();
  await expect(page.locator(".mc-total")).toContainText("420");
  await step(4);
  await page.locator('input[name="fact-placement"]').first().check();
  await step(5);
  await addDim("dim_products");
  await target("category");
  await target("product_name");
  await addDim("dim_customers");
  await target("city");
  await target("name");
  await addDim("dim_dates");
  await target("year_month");
  await target("quarter");
  await step(6);
  await dim("dim_products");
  await page.locator('[name="key-kind"]').last().check();
  await expect(page.locator(".flow-reference")).toContainText("dim_products.product_sk");
  await expect(page.locator(".sc-origin")).toContainText("Surrogate key");
  await expect(page.locator(".sc-origin")).toContainText("master_products.product_id");
  await step(7);
  await page.locator('[name="lookup-kind"]').last().check();
  await expect(page.locator(".sc-origin")).toContainText("dim_products.product_sk");
  await dim("dim_dates");
  await page.locator('[name="lookup-kind"]').first().check();
  await step(8);
  await dim("dim_products");
  await page.locator(".sc-design-handoff .btn").click();
  await page.getByRole("button", { name: "All tables", exact: true }).click();
  await expect(page.locator(".sc-mod-canvas-body .react-flow__edge")).toHaveCount(3);
  await page.getByRole("button", { name: "Expand", exact: true }).click();
  const preview = page.getByRole("dialog");
  await preview.getByRole("button", { name: "Mapping" }).click();
  await expect(
    preview
      .locator(".sc-lineage tr", { hasText: "dim_products.product_sk" })
      .filter({ hasText: "Surrogate key" }),
  ).toContainText("master_products.product_id");
  await expect(preview.locator(".sc-lineage")).toContainText("dim_products.valid_from");
  await preview.getByRole("button", { name: "Close", exact: true }).click();
  await expect(page.locator(".sc-history-lookup")).toContainText("41");
  await page.locator(".sc-history-dates button").last().click();
  await expect(page.locator(".sc-history-lookup")).toContainText("42");
  await step(9);
  await page.locator('input[name="missing-policy"]').first().check();
  await page.locator(".sc-work-foot .btn-primary").click();
  await expect(page.locator(".sc-mod-stepper [data-done=true]")).toHaveCount(9);
  await expect(page.locator(".sc-model-report > section")).toHaveCount(3);
});

for (const [slug, pk] of [
  ["event-tracking", "fact_click_events.event_id"],
  ["ride-sharing", "fact_trips.trip_id"],
]) {
  test(`Guided modeling builds the grain from the source in ${slug}`, async ({ page }) => {
    await page.goto(`/#/practice/modeling/${slug}`);
    const next = page.locator(".sc-work-foot .btn-primary");
    await page.locator(".sc-mod-panel .sys-option").first().click();
    await next.click();
    await page.getByRole("button", { name: "Add table", exact: true }).click();
    await page.locator("input[name=grain]").first().check();
    if (slug === "event-tracking") {
      await expect(next).toBeDisabled();
      await page.locator(".sc-check-toggle input").check();
    }
    await page.getByRole("button", { name: pk, exact: true }).click();
    await expect(page.locator(".sc-origin")).toContainText("Primary key");
    await next.click();
    await page.locator(".mc-measures > .btn").click();
    await page.getByRole("button", { name: "Sample", exact: true }).click();
    await page.getByRole("button", { name: "Confirm", exact: true }).click();
    await expect(page.locator(".sc-mod-stepper [data-done=true]")).toHaveCount(9);
    await page.getByRole("button", { name: "Restore draft", exact: true }).click();
    await expect(page.locator(".sc-mod-stepper [data-done=true]")).toHaveCount(2);
  });
}
