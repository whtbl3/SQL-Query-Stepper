import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const template = readFileSync("../datasets/interview_cases/authoring/sql/TEMPLATE.yaml", "utf8");

test("YAML drives the Vietnamese preview, grading and a local draft", async ({ page }) => {
  await page.goto("/#/author/sql");
  const source = page.getByRole("textbox", { name: "Nội dung YAML" });
  await source.fill(template);
  const title = page.getByRole("heading", { name: "Khách chưa từng đặt đơn" });
  await expect(title).toBeVisible();
  await expect(page.locator("[data-expected-output]")).toBeVisible();
  await source.fill("id: [");
  await expect(page.getByRole("alert")).toContainText("Cú pháp YAML");
  await expect(title).toBeVisible();
  await page.getByRole("alert").getByRole("button").click();
  await expect(source).toBeFocused();
  page.once("dialog", (dialog) => dialog.accept());
  await page.locator("input[type=file]").setInputFiles({
    name: "khach-hang.yml",
    mimeType: "application/yaml",
    buffer: Buffer.from(template),
  });
  await expect(page.getByRole("alert")).toHaveCount(0);
  await page.getByRole("button", { name: "Lưu nháp", exact: true }).click();
  await page.reload();
  await expect(title).toBeVisible();
  await expect(page.locator(".studio-file")).toContainText("khach-hang.yml");
  await page.getByRole("button", { name: "Thử lời giải", exact: true }).click();
  const sql = page.locator(".studio-testbody .cm-content");
  await sql.fill("SELECT customer_id, name FROM customers WHERE FALSE");
  await page.getByRole("button", { name: "Chạy tất cả kiểm thử" }).click();
  await expect(page.locator(".studio-reports")).toContainText("Failed");
  expect(await page.evaluate(() => document.documentElement.scrollHeight)).toBeLessThanOrEqual(900);
  await expect(source).not.toContainText("WHERE FALSE");
  await page.getByRole("button", { name: "Cập nhật YAML", exact: true }).click();
  await expect(page.locator(".studio-file")).toContainText("Chưa lưu");
  await page.getByRole("button", { name: "Lưu nháp", exact: true }).click();
  expect(await page.evaluate(() => localStorage.getItem("chalkline.author.sql.yaml"))).toContain(
    "WHERE FALSE",
  );
});

test("mobile switches between source, learner preview and testing", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/#/author/sql");
  const menu = page.locator(".studio-toolbar").getByRole("button", { name: "Menu", exact: true });
  await expect(menu).toBeVisible();
  expect(await menu.evaluate((button) => button.getBoundingClientRect().left)).toBe(0);
  await menu.click();
  const navigation = page.getByRole("dialog", { name: "Main navigation" });
  await expect(navigation).toBeVisible();
  await expect(
    navigation.getByRole("button", { name: /Thu gọn menu|Close navigation/ }),
  ).toHaveCount(1);
  await navigation.getByRole("button", { name: "Thu gọn menu" }).click();
  await expect(navigation).toBeHidden();
  await expect(menu).toBeFocused();

  await page.locator(".studio-source").evaluate((el, text) => {
    const transfer = new DataTransfer();
    transfer.items.add(new File([text], "preview.yaml", { type: "text/yaml" }));
    el.dispatchEvent(
      new DragEvent("drop", { bubbles: true, cancelable: true, dataTransfer: transfer }),
    );
  }, template);
  await page.getByRole("button", { name: "Xem trước", exact: true }).click();
  await expect(page.locator(".studio-source")).toBeHidden();
  await expect(page.getByRole("heading", { name: "Khách chưa từng đặt đơn" })).toBeVisible();
  await page.getByRole("button", { name: "Thử làm bài" }).click();
  await page.getByRole("button", { name: "Nộp thử" }).click();
  await expect(page.locator(".studio-reports")).toContainText("Failed");
  await page.getByRole("button", { name: "Kiểm thử", exact: true }).click();
  await expect(page.locator(".studio-testbody")).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
});

test("a broken reference can be repaired in the SQL pane before any valid preview", async ({
  page,
}) => {
  await page.goto("/#/author/sql");
  const sample = readFileSync(
    "../datasets/interview_cases/authoring/sql/sample-paid-revenue-by-customer.yaml",
    "utf8",
  );
  await page
    .getByRole("textbox", { name: "Nội dung YAML" })
    .fill(sample.replace("SUM(o.amount)", "SUM(o.missing_amount)"));
  await expect(page.getByRole("alert")).toContainText("missing_amount");
  await page.getByRole("button", { name: "Thử lời giải", exact: true }).click();
  const sql = page.locator(".studio-testbody .cm-content");
  const broken = await sql.innerText();
  expect(broken).toContain("missing_amount");
  await sql.fill(broken.replace("missing_amount", "amount"));
  await page.getByRole("button", { name: "Chạy dữ liệu mẫu", exact: true }).click();
  await expect(page.locator(".studio-testbody table")).toContainText("Binh");
  await page.getByRole("button", { name: "Cập nhật YAML", exact: true }).click();
  await expect(
    page.getByRole("heading", { name: "Doanh thu đã thanh toán theo khách" }),
  ).toBeVisible();
  await expect(page.getByRole("alert")).toHaveCount(0);
});

test("the inline hint example opens the official template and protects current work", async ({
  page,
}) => {
  await page.goto("/#/author/sql");
  const example = page.locator(".studio-example");
  await expect(example.getByText("Cẩn thận với customer_id NULL", { exact: false })).toBeVisible();
  await example.getByRole("button", { name: "Mở đề YAML mẫu" }).click();
  await expect(page.getByRole("heading", { name: "Khách chưa từng đặt đơn" })).toBeVisible();
  await page.getByRole("textbox", { name: "Nội dung YAML" }).fill("id: dang-soan");
  await example.locator("summary").click();
  page.once("dialog", (d) => d.dismiss());
  await example.getByRole("button", { name: "Mở đề YAML mẫu" }).click();
  await expect(page.getByRole("textbox", { name: "Nội dung YAML" })).toHaveText("id: dang-soan");
});

test("publish reports the server error and confirms a successful retry near the toolbar", async ({
  page,
}) => {
  let attempts = 0;
  await page.route("**/api/authoring/sql/save", (route) => {
    attempts++;
    return attempts === 1
      ? route.fulfill({ status: 422, json: { detail: { problems: ["Tệp YAML đã tồn tại"] } } })
      : route.fulfill({ json: { saved: "customers-without-orders" } });
  });
  await page.goto("/#/author/sql");
  const source = page.getByRole("textbox", { name: "Nội dung YAML" });
  await source.fill(template);
  await page.getByRole("button", { name: "Kiểm tra", exact: true }).click();

  const publish = page.getByRole("button", { name: "Xuất bản", exact: true });
  const confirm = page.getByRole("button", { name: "Xác nhận xuất bản" });
  const feedback = page.locator(".studio-feedback");
  await expect(page.locator('.studio-steps [aria-current="step"]')).toContainText("Xuất bản");
  await publish.click();
  await confirm.click();
  await expect(feedback).toContainText("Xuất bản thất bại");
  await expect(feedback).toContainText("Tệp YAML đã tồn tại");
  await expect(source).toContainText("id:");

  await publish.click();
  await confirm.click();
  await expect(feedback).toContainText("Xuất bản thành công");
  await expect(feedback).toContainText("Chủ đề:");
  await expect(feedback.getByRole("link", { name: /Mở đề vừa xuất bản/ })).toHaveAttribute(
    "href",
    /\/example-customers-without-orders$/,
  );
});

test("Studio uses the Practice editor and problem panel colors", async ({ page }) => {
  const background = (selector: string) =>
    page.locator(selector).evaluate((node) => getComputedStyle(node).backgroundColor);
  for (const theme of ["light", "dark"]) {
    await page.goto("/#/practice/interviews/paid-revenue");
    await page.locator(".exercise-work").waitFor();
    await page
      .locator("html")
      .evaluate((node, theme) => node.setAttribute("data-theme", theme), theme);
    const practice = {
      editor: await background(".exercise-work .cm-editor"),
      brief: await background(".exercise:has(.exercise-task-panel)"),
    };
    const interviewMenu = page.getByRole("button", { name: "Menu", exact: true });
    await expect(interviewMenu).toBeVisible();
    expect(await interviewMenu.evaluate((button) => button.getBoundingClientRect().left)).toBe(0);

    await page.goto("/#/author/sql");
    await page.locator(".studio-code .cm-editor").waitFor();
    await page
      .locator("html")
      .evaluate((node, theme) => node.setAttribute("data-theme", theme), theme);
    const studio = {
      editor: await background(".studio-code .cm-editor"),
      brief: await background(".studio-preview"),
    };
    expect(studio, theme).toEqual(practice);
    const menu = page.locator(".studio-toolbar").getByRole("button", { name: "Menu", exact: true });
    await expect(menu).toBeVisible();
    expect(await menu.evaluate((button) => button.getBoundingClientRect().left)).toBe(0);
    await menu.press("Enter");
    const navigation = page.getByRole("dialog", { name: "Main navigation" });
    await expect(navigation).toBeVisible();
    await page.keyboard.press("Escape");
    await expect(navigation).toBeHidden();
    await expect(menu).toBeFocused();

    await expect(page.locator(".app-shell")).toHaveAttribute("data-workspace", "true");
    const previewX = await page
      .locator(".studio-preview")
      .evaluate((node) => node.getBoundingClientRect().x);
    const sourceX = await page
      .locator(".studio-source")
      .evaluate((node) => node.getBoundingClientRect().x);
    expect(previewX).toBeLessThan(sourceX);
  }
});

test("Studio verifies a SQLite answer declared alongside the reference SQL", async ({ page }) => {
  await page.goto("/#/author/sql");
  const yaml = template.replace("\nsolution: |", "\nsolution: &reference |");
  await page
    .getByRole("textbox", { name: "Nội dung YAML" })
    .fill(`${yaml}\nsolutions:\n  sqlite: *reference\n`);
  await page.getByRole("button", { name: "Kiểm tra", exact: true }).click();
  await expect(page.locator(".studio-status")).toContainText("DuckDB, SQLite");
  await expect(page.getByRole("button", { name: "Xuất bản", exact: true })).toBeEnabled();
});

test("Show answer follows the active engine and inserts that engine's code", async ({ page }) => {
  const answers = {
    postgres: "SELECT 101 AS example_value",
    sqlite: "SELECT 202 AS example_value",
    pandas: "def revenue_from_paid_orders(orders):\n    return orders.head(3)",
  };
  await page.route("**/api/interviews", async (route) => {
    const response = await route.fetch();
    const catalog = await response.json();
    const item = catalog.cases.find((entry: { id: string }) => entry.id === "paid-revenue");
    item.answer_engines = Object.keys(answers);
    catalog.engines = catalog.engines.map((engine: { name: string; available: boolean }) => ({
      ...engine,
      available: engine.name in answers,
    }));
    await route.fulfill({ response, json: catalog });
  });
  await page.route("**/api/interviews/paid-revenue/solution", (route) =>
    route.fulfill({
      json: { sql: "SELECT 0", solutions: answers, explanation: { vi: [], en: [] } },
    }),
  );
  await page.goto("/#/practice/interviews/paid-revenue");
  await page.getByRole("button", { name: "Show answer", exact: true }).click();
  const answer = page.locator(".iv-solution");
  await expect(answer).toContainText(answers.postgres);
  const picker = page.getByRole("button", { name: /^Engine:/ });
  await picker.click();
  await page.getByRole("option", { name: /^SQLite/ }).click();
  await expect(answer).toContainText(answers.sqlite);
  await picker.click();
  await page.getByRole("option", { name: /^pandas/ }).click();
  await expect(answer).toContainText("return orders.head(3)");
  await answer.getByRole("button", { name: "Use in editor" }).click();
  await expect(page.locator(".python-editor .cm-content")).toContainText("return orders.head(3)");
});

test("recent SQL problems are labeled New and notifications link to their topic and problem", async ({
  page,
}) => {
  await page.route("**/api/interviews", async (route) => {
    const response = await route.fetch();
    const catalog = await response.json();
    const recent = catalog.cases.find((entry: { id: string }) => entry.id === "paid-revenue");
    recent.published_at = new Date().toISOString();
    recent.topic = "Revenue reporting";
    const older = catalog.cases.find((entry: { id: string }) => entry.id === "second-salary");
    older.published_at = "2000-01-01T00:00:00Z";
    await route.fulfill({ response, json: catalog });
  });

  await page.goto("/#/practice/interviews");
  const rows = page.locator(".iv-rows tr");
  await expect(rows.first().getByText("New", { exact: true })).toBeVisible();
  await expect(rows.first()).toContainText("Revenue reporting");
  const bell = page.locator(".iv-library-head .shell-page-actions").getByLabel("Thông báo đề mới");
  await bell.click();
  const panel = page.locator(".iv-notifications-panel");
  await expect(panel.getByRole("link")).toHaveCount(1);
  await expect(panel.getByRole("link")).toHaveAttribute("href", /\/paid-revenue$/);
  await page.setViewportSize({ width: 390, height: 844 });
  await expect(panel).toBeInViewport({ ratio: 1 });
  await panel.getByRole("button", { name: "Revenue reporting" }).click();
  await expect(panel).toBeHidden();
  await expect(rows).toHaveCount(1);
  await bell.click();
  await panel.getByRole("link").click();
  await expect(page).toHaveURL(/\/paid-revenue$/);
  await expect(page.locator(".iv-unit")).toBeVisible();
});

test("Python Studio guides checking and publishing a function problem", async ({ page }) => {
  await page.route("**/api/authoring/python/save", (route) =>
    route.fulfill({ json: { id: "pyi-two-sum", topic: "Arrays & hashing" } }),
  );
  await page.goto("/#/author/python");
  await expect(page.getByRole("heading", { name: "Tạo đề", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "Python", exact: true })).toHaveAttribute(
    "aria-current",
    "page",
  );
  const publish = page.getByRole("button", { name: "Xuất bản", exact: true });
  await expect(publish).toBeDisabled();
  await page.getByRole("button", { name: "Mở đề mẫu", exact: true }).click();
  const editor = page.getByRole("textbox", { name: "Nội dung YAML" });
  await expect(editor).toContainText("count_even");
  const original = readFileSync("../datasets/python_interviews/authoring/TEMPLATE.yaml", "utf8");
  const [chooser] = await Promise.all([
    page.waitForEvent("filechooser"),
    page.getByRole("button", { name: "Mở YAML", exact: true }).click(),
  ]);
  page.once("dialog", (dialog) => dialog.accept());
  await chooser.setFiles({
    name: "de-dem-so-chan.yml",
    mimeType: "application/yaml",
    buffer: Buffer.from(original),
  });
  await expect(page.locator(".studio-file")).toContainText("de-dem-so-chan.yml");
  const check = page.getByRole("button", { name: "Kiểm tra", exact: true });
  await check.click();
  await expect(page.locator(".studio-reports")).toContainText("Passed");
  await expect(page.locator(".studio-reports li")).toHaveCount(4);
  await expect(publish).toBeEnabled();

  await editor.fill(original.replace("expected: 2", "expected: 99"));
  await expect(publish).toBeDisabled();
  await check.click();
  await expect(page.getByRole("alert")).toContainText("Mixed values");
  await expect(page.locator(".studio-reports")).toContainText("Failed");
  await expect(publish).toBeDisabled();
  page.once("dialog", (dialog) => dialog.accept());
  await page.locator(".studio-source").evaluate((node, text) => {
    const dataTransfer = new DataTransfer();
    dataTransfer.items.add(new File([text], "de-da-sua.yaml", { type: "application/yaml" }));
    node.dispatchEvent(new DragEvent("drop", { dataTransfer, bubbles: true, cancelable: true }));
  }, original);
  await expect(page.locator(".studio-file")).toContainText("de-da-sua.yaml");
  await check.click();
  await publish.click();
  await page.getByRole("button", { name: "Xác nhận xuất bản" }).click();
  await expect(page.locator(".studio-status")).toContainText("Xuất bản thành công");
  await page.getByRole("link", { name: /Mở đề vừa xuất bản/ }).click();
  await expect(page).toHaveURL(/\/pyi-two-sum$/);
  await expect(page.locator(".python-editor .cm-content")).toBeVisible();
});

test("one authoring menu opens Studio and switching languages keeps both drafts", async ({
  page,
}) => {
  await page.goto("/#/practice/interviews");
  await page.locator(".avatar-menu summary").click();
  const entry = page.locator(".avatar-panel").getByRole("link", { name: /^Tạo đề/ });
  await expect(entry).toHaveCount(1);
  await entry.click();
  await expect(page).toHaveURL(/#\/author\/sql$/);

  const tabs = page.getByRole("navigation", { name: "Loại đề" });
  const source = page.getByRole("textbox", { name: "Nội dung YAML" });
  const actions = page.getByRole("main").locator(".studio-toolbar .studio-tools button");
  const steps = page.getByRole("list", { name: "Các bước tạo đề" });
  const toolbar = page.getByRole("main").locator(".studio-toolbar");
  const checkWorkflow = async () => {
    await expect(actions).toHaveText(["Mở đề mẫu", "Lưu nháp", "Kiểm tra", "Xuất bản"]);
    await expect(steps.getByRole("listitem")).toHaveCount(3);
  };
  await checkWorkflow();
  const sqlToolbarTop = await toolbar.evaluate((node) => node.getBoundingClientRect().top);
  const sqlText = `${template}\n# đang soạn SQL`;
  await source.fill(sqlText);
  await tabs.getByRole("link", { name: "Python", exact: true }).click();
  await expect(page).toHaveURL(/#\/author\/python$/);
  await checkWorkflow();
  expect(await toolbar.evaluate((node) => node.getBoundingClientRect().top)).toBe(sqlToolbarTop);
  const pythonText = "id: pyi-dang-soan\n# bản nháp Python";
  await source.fill(pythonText);
  await tabs.getByRole("link", { name: "SQL", exact: true }).click();
  await expect(source).toContainText("# đang soạn SQL");
  await tabs.getByRole("link", { name: "Python", exact: true }).click();
  await expect(source).toContainText("# bản nháp Python");
});
