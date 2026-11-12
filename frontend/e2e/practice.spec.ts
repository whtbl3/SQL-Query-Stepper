import { expect, test } from "@playwright/test";

test.use({ storageState: { cookies: [], origins: [] } });

test("Practice là trang của app: mở từ thanh nav, lọc, tìm và mở bài trên trang riêng", async ({
  page,
}) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await page.locator(".practice-nav summary").click();
  await page
    .getByRole("link", { name: /Thiết kế dữ liệu/ })
    .first()
    .click();
  await expect(page).toHaveURL(/#\/practice\/modeling$/);
  await expect(page).toHaveTitle("Thiết kế dữ liệu, Chalkline");
  await expect(page.locator(".practice-nav")).not.toHaveAttribute("open", "");
  await expect(page.getByRole("link", { name: "Chalkline, trang chủ" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Đăng nhập" })).toBeVisible();
  const cards = page.locator(".practice-card");
  await expect(cards).toHaveCount(43);
  await expect(page.locator(".practice-count")).toHaveText("43 bài tập");
  await page.getByRole("button", { name: /Tất cả độ khó/ }).click();
  await page.getByRole("radio", { name: "Khó" }).click({ force: true });
  await expect(cards).toHaveCount(15);
  await page.locator(".filter-trigger", { hasText: "Khó" }).click();
  await page.getByRole("button", { name: "Đặt lại" }).click();
  await page.keyboard.press("Escape");
  await expect(cards).toHaveCount(43);
  await page.getByPlaceholder("Tìm bài hoặc chủ đề…").fill("thương mại điện tử");
  await expect(cards.first()).toContainText("Star schema cho thương mại điện tử");

  // Spec 052: an exercise has a page of its own, its brief beside its schema draft.
  await cards.first().click();
  await expect(page).toHaveURL(/#\/practice\/modeling\/ecommerce-star$/);
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(
    "Star schema cho thương mại điện tử",
  );
  await expect(page).toHaveTitle(/Star schema cho thương mại điện tử/);
  await expect(page.getByRole("heading", { name: "Yêu cầu" })).toBeVisible();
  const hint = page.locator(".mw-brief .exercise-hints details", { hasText: "Gợi ý 1" });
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
  await expect(work.locator(".er-error")).toContainText("Tên chỉ gồm chữ không dấu");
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
  await expect(work.locator(".mw-message")).toContainText("tự nối → dim_customers.customer_id");

  await work.getByRole("button", { name: "Check" }).click();
  await expect(work.locator(".mw-results-head")).toContainText(/\d+\/\d+ passed/);
  const facts = work.locator(".modeling-report li", { hasText: "fact_orders" }).first();
  await expect(facts).toContainText("Thiếu");
  await expect(facts).toContainText("quantity");

  // The draft is kept in this browser.
  await page.reload();
  await expect(page.locator(".mw-canvas .er-table")).toHaveCount(2);
  await expect(page.locator(".mw-canvas .react-flow__edge")).toHaveCount(1);
  await page
    .getByRole("navigation", { name: "Đường dẫn" })
    .getByRole("link", { name: "Thiết kế dữ liệu" })
    .click();
  await expect(page).toHaveURL(/#\/practice\/modeling$/);
});

test("Một bài thiết kế không có thì báo không tìm thấy", async ({ page }) => {
  await page.goto("/#/practice/modeling/khong-co-bai-nay");
  await expect(page.getByRole("heading", { name: "Không tìm thấy bài này." })).toBeVisible();
  await expect(page.getByRole("link", { name: "Về thư viện bài tập" })).toBeVisible();
});

test("Interviews: thư viện VI/EN, chạy SQL thật, giữ bản nháp và đánh dấu sample", async ({
  page,
}) => {
  await page.goto("/datacravio/interviews.html");
  await expect(page).toHaveURL(/#\/practice\/interviews$/);
  const rows = page.locator(".iv-problem-list tbody tr");
  await expect(rows).toHaveCount(16);
  await expect(page.locator(".practice-card")).toHaveCount(0);
  await page.getByRole("button", { name: "EN", exact: true }).click();
  await page.getByRole("searchbox").fill("salary");
  await expect(rows).toHaveCount(3);
  await page.getByRole("searchbox").fill("");
  await page.getByRole("button", { name: "All companies" }).click();
  await page.getByRole("radio", { name: "Stripe", exact: true }).click({ force: true });
  await expect(rows).toHaveCount(1);
  await page.keyboard.press("Escape");
  await page.goto("/#/practice/interviews/second-salary");
  await expect(page.locator(".iv-workspace")).toHaveAttribute("lang", "en");
  await expect(page.getByRole("button", { name: "Run SQL", exact: true })).toBeVisible();
  await page.getByRole("button", { name: "Show solution", exact: true }).click();
  await page.getByRole("button", { name: "Use in editor", exact: true }).click();
  const editor = page.locator(".iv-editor .cm-content");
  const sql = await editor.innerText();
  await page.getByRole("button", { name: "Check sample", exact: true }).click();
  await expect(page.locator(".iv-editor-actions output")).toContainText("PASS");
  await expect(page.locator(".iv-results .result-scroll tbody tr")).toHaveCount(1);
  await page.screenshot({ path: "/tmp/interviews-workspace.png" });
  await page.getByRole("button", { name: "VI", exact: true }).click();
  await expect(page.locator(".iv-workspace")).toHaveAttribute("lang", "vi");
  await expect(editor).toHaveText(sql);
  await page.reload();
  await expect(editor).toHaveText(sql);
  await page.getByRole("button", { name: "Run SQL", exact: true }).click();
  await expect(page.locator(".iv-results .result-scroll tbody tr")).toHaveCount(1);
  await page.getByRole("button", { name: "Expand results", exact: true }).click();
  await expect(editor).not.toBeVisible();
  await page.keyboard.press("Escape");
  await expect(editor).toBeVisible();
  await page.getByRole("link", { name: /Thư viện phỏng vấn/ }).click();
  await expect(page.locator(".iv-problem-list [aria-label='Đã khớp dữ liệu mẫu']")).toHaveCount(1);
});

test("Interview: không tìm thấy bài và bố cục màn hình nhỏ", async ({ page }) => {
  await page.goto("/#/practice/interviews/missing");
  await expect(page.getByRole("heading", { name: "Không tìm thấy bài này." })).toBeVisible();
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/#/practice/interviews/second-salary");
  await expect(page.locator(".iv-editor .cm-content")).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(391);
});
