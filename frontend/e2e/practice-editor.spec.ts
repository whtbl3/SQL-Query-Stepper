import { expect, test } from "@playwright/test";

test.beforeEach(async ({ page }) => {
  await page.addInitScript(() => {
    localStorage.setItem("chalkline.exercise-editor-share", "0.8");
    localStorage.setItem(
      "sqlstepper.progress",
      JSON.stringify({
        v: 2,
        done: [],
        skipped: ["basic-06/quiz"],
        last: null,
      }),
    );
  });
  await page.route("**/api/sql/execute", (route) =>
    route.fulfill({
      json: {
        engine: "postgresql",
        columns: ["customer_id"],
        rows: [[1]],
        truncated: false,
      },
    }),
  );
  await page.route("**/api/content/exercise/expected", (route) =>
    route.fulfill({
      json: {
        columns: ["customer_id"],
        rows: [[1]],
        row_count: 1,
        ordered: false,
      },
    }),
  );
  await page.goto("/#/lesson/basic-06/practice");
});

test("Tab indents SQL, Shift+Tab outdents, undo works and Escape then Tab leaves the editor", async ({
  page,
}) => {
  const exercise = page.locator('[data-content-block="exercise"]:visible');
  const editor = exercise.locator(".cm-content");
  await editor.click();
  await page.keyboard.press("ControlOrMeta+a");
  await page.keyboard.insertText("SELECT customer_id\nFROM customers;");
  await page.keyboard.press("ControlOrMeta+a");
  await page.keyboard.press("Tab");
  await expect(editor).toBeFocused();
  await expect(editor.locator(".cm-line").first()).toHaveText("  SELECT customer_id");
  await expect(editor.locator(".cm-line").last()).toHaveText("  FROM customers;");
  await page.keyboard.press("Shift+Tab");
  await expect(editor).toBeFocused();
  await expect(editor.locator(".cm-line").first()).toHaveText("SELECT customer_id");
  await page.keyboard.press("ControlOrMeta+z");
  await expect(editor.locator(".cm-line").first()).toHaveText("  SELECT customer_id");
  await page.keyboard.press("ControlOrMeta+Enter");
  await expect(exercise.locator('[data-result-side="actual"] .result-count')).toHaveText("1 row");
  await expect(editor).toBeFocused();
  await page.keyboard.press("Escape");
  await page.keyboard.press("Tab");
  await expect(editor).not.toBeFocused();
});

test("Format SQL preserves literals and comments, supports undo and leaves invalid SQL intact", async ({
  page,
}) => {
  const exercise = page.locator('[data-content-block="exercise"]:visible');
  const editor = exercise.locator(".cm-content");
  const source =
    "select customer_id, name from customers where name = 'from select' -- keep me\norder by customer_id;";
  await expect(page.locator(".exercise-deck-head")).toHaveCount(0);
  await expect(exercise.locator(".exercise-kbd")).toHaveCount(0);
  await expect(exercise.locator(".cm-foldGutter")).toBeHidden();
  const formatButton = exercise.getByRole("button", { name: "Format SQL", exact: true });
  await expect(formatButton.locator("svg")).toBeVisible();
  await expect(formatButton).toHaveText("");
  await expect(exercise.locator(".sql-editor .sql-format-toolbar")).toHaveCount(0);
  await expect(exercise.locator(".exercise-layout-bar .engine-badge")).toBeVisible();
  const editorBox = await exercise.locator(".sql-editor").boundingBox();
  const buttonBox = await formatButton.boundingBox();
  expect(editorBox).not.toBeNull();
  expect(buttonBox).not.toBeNull();
  if (editorBox && buttonBox) {
    expect(buttonBox.height).toBeLessThanOrEqual(28);
    expect(editorBox.x + editorBox.width - buttonBox.x - buttonBox.width).toBeLessThanOrEqual(16);
  }
  await editor.click();
  await page.keyboard.press("ControlOrMeta+a");
  await page.keyboard.insertText(source);
  await exercise.getByRole("button", { name: "Format SQL", exact: true }).click();
  await expect(editor.locator(".cm-line").first()).toHaveText("SELECT");
  await expect(editor).toContainText("'from select'");
  await expect(editor).toContainText("-- keep me");
  await expect(editor).toBeFocused();
  await page.keyboard.press("ControlOrMeta+z");
  expect(await editor.innerText()).toBe(source);
  await page.keyboard.press("Alt+Shift+f");
  await expect(editor.locator(".cm-line").first()).toHaveText("SELECT");
  await page.screenshot({ path: "/tmp/practice-format-desktop.png", animations: "disabled" });
  await page.keyboard.press("ControlOrMeta+a");
  const invalid = "select 'unterminated";
  await page.keyboard.insertText(invalid);
  await exercise.getByRole("button", { name: "Format SQL", exact: true }).click();
  await expect(exercise.locator(".sql-format-error")).toBeVisible();
  expect(await editor.innerText()).toBe(invalid);
  await page.keyboard.press("ControlOrMeta+a");
  await page.keyboard.insertText("select customer_id from customers");
  await expect(exercise.locator(".sql-format-error")).toBeHidden();
  await page.keyboard.press("ControlOrMeta+Enter");
  await expect(exercise.locator('[data-result-side="actual"] .result-count')).toHaveText("1 row");
  await expect(exercise.locator(".result-comparison")).not.toContainText(
    "Các giá trị hiển thị khớp",
  );
  await expect(exercise.locator(".result-comparison")).not.toContainText("xét thứ tự dòng");
  await page.setViewportSize({ width: 390, height: 844 });
  await expect(exercise.getByRole("button", { name: "Format SQL", exact: true })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.screenshot({ path: "/tmp/practice-format-mobile.png", animations: "disabled" });
});

test("the practice title selects published topics and keeps the existing quiz gate", async ({
  page,
}) => {
  const picker = page.getByRole("button", { name: "Choose practice topic", exact: true });
  const search = page.getByRole("searchbox", { name: "Search practice topics" });
  const menu = page.getByRole("dialog", { name: "Practice topics", exact: true });
  await picker.click();
  await expect(search).toBeFocused();
  await search.fill("no matching topic 123");
  await expect(menu).toContainText("No topics found.");
  await page.keyboard.press("Escape");
  await expect(menu).toBeHidden();
  await expect(picker).toBeFocused();
  await picker.click();
  await search.fill("ham so");
  await expect(menu.getByRole("link", { name: "Các hàm số trong SQL", exact: true })).toBeVisible();
  await page.keyboard.press("ArrowDown");
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/#\/lesson\/basic-26\/practice$/);
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Các hàm số trong SQL");
  await expect(page.getByText("Làm xong quiz trước đã")).toBeVisible();
  await picker.click();
  await search.fill("where");
  await menu.locator('a[href="/#/lesson/basic-06/practice"]').click();
  await expect(page.locator('[data-content-block="exercise"]:visible')).toBeVisible();
  await expect(page.getByRole("button", { name: "Format SQL", exact: true })).toHaveCount(1);
  await picker.click();
  await expect(menu.locator('[aria-current="page"]')).toHaveCount(1);
  await page.screenshot({ path: "/tmp/practice-topics-desktop.png", animations: "disabled" });
  await page.keyboard.press("Escape");
  await page.getByRole("button", { name: "Chuyển sang giao diện tối" }).click();
  await picker.click();
  await page.screenshot({ path: "/tmp/practice-topics-dark.png", animations: "disabled" });
  await page.keyboard.press("Escape");
  await page.setViewportSize({ width: 390, height: 844 });
  await expect(picker).toBeVisible();
  await picker.click();
  await expect(search).toBeFocused();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.screenshot({ path: "/tmp/practice-topics-mobile.png", animations: "disabled" });
});

test("the divider resizes both columns with pointer and keyboard and remembers its width", async ({
  page,
}) => {
  const exercise = page.locator('[data-content-block="exercise"]:visible');
  const divider = exercise.getByRole("separator", {
    name: "Resize problem and editor",
  });
  const before = await exercise.locator(".exercise-work").boundingBox();
  const handle = await divider.boundingBox();
  if (!before || !handle) throw new Error("Practice columns are missing");
  await page.mouse.move(handle.x + handle.width / 2, handle.y + handle.height / 2);
  await page.mouse.down();
  await page.mouse.move(handle.x + 150, handle.y + handle.height / 2, { steps: 8 });
  await page.mouse.up();
  const after = await exercise.locator(".exercise-work").boundingBox();
  expect(after?.width).toBeLessThan(before.width - 100);
  const dragged = Number(await divider.getAttribute("aria-valuenow"));
  await divider.focus();
  await page.keyboard.press("ArrowLeft");
  const adjusted = Number(await divider.getAttribute("aria-valuenow"));
  expect(adjusted).toBeLessThan(dragged);
  await page.reload();
  await expect(divider).toHaveAttribute("aria-valuenow", String(adjusted));
  await page.route("**/api/content/exercise/grade", (route) =>
    route.fulfill({ json: { status: "correct", message: "Chính xác!" } }),
  );
  await exercise.getByRole("button", { name: /Submit/ }).click();
  await expect(exercise.locator("output")).toContainText("PASS");
  await exercise.getByRole("button", { name: /^Next$/ }).click();
  await expect(divider).toHaveAttribute("aria-valuenow", String(adjusted));
  await page.setViewportSize({ width: 390, height: 844 });
  await expect(divider).toBeHidden();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
});

test("PASS stays beside the editor, results remain visible, and a small split still leaves room to compare", async ({
  page,
}) => {
  let correct = false;
  await page.route("**/api/content/exercise/grade", (route) =>
    route.fulfill({
      json: {
        status: correct ? "correct" : "incorrect",
        message: correct
          ? "Chính xác. Kết quả khớp với kết quả mong đợi trên dữ liệu thật."
          : "Kết quả chưa khớp.",
      },
    }),
  );
  const exercise = page.locator('[data-content-block="exercise"]:visible');
  await exercise.getByRole("button", { name: /Submit/ }).click();
  await expect(exercise.locator("output")).toContainText("Not quite");
  correct = true;
  await exercise.getByRole("button", { name: /Submit/ }).click();
  await expect(exercise.locator("output")).toContainText("PASS");
  await expect(exercise.locator("output")).toContainText("Matches expected output.");
  await expect(exercise.locator("output")).not.toContainText("Chính xác");
  await expect(exercise.locator('[data-result-side="actual"] .result-count')).toHaveText("1 row");
  await expect(exercise.getByRole("dialog")).toBeHidden();
  await expect(
    exercise.getByRole("separator", { name: "Resize editor and results" }),
  ).toHaveAttribute("aria-valuenow", "80");
  expect(
    (await exercise.locator(".exercise-console").boundingBox())?.height,
  ).toBeGreaterThanOrEqual(200);
  await page.screenshot({ path: "/tmp/practice-pass.png", animations: "disabled" });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await expect(exercise.locator(".exercise-verdict-icon")).toHaveCSS("animation-name", "none");
  await page.setViewportSize({ width: 390, height: 844 });
  await exercise.locator(".cm-content").focus();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await exercise.locator(".cm-content").click();
  await page.keyboard.press("ControlOrMeta+End");
  await page.keyboard.insertText(" ");
  await expect(exercise.getByRole("button", { name: /Submit/ })).toBeVisible();
  await exercise.getByRole("button", { name: /Submit/ }).click();
  await expect(exercise.locator("output")).toContainText("PASS");
  await exercise.getByRole("button", { name: /^Next$/ }).click();
  await expect(page.locator('[data-content-block="exercise"]').first()).toBeHidden();
  await expect(page.locator('[data-content-block="exercise"]').nth(1)).toBeVisible();
});

test("a late grade never marks edited SQL as passed", async ({ page }) => {
  let finish = () => {};
  const pending = new Promise<void>((resolve) => {
    finish = resolve;
  });
  await page.route("**/api/content/exercise/grade", async (route) => {
    await pending;
    await route.fulfill({ json: { status: "correct", message: "Chính xác!" } });
  });
  const exercise = page.locator('[data-content-block="exercise"]:visible');
  const request = page.waitForRequest("**/api/content/exercise/grade");
  await exercise.getByRole("button", { name: /Submit/ }).click();
  await request;
  await exercise.locator(".cm-content").click();
  await page.keyboard.insertText("SELECT ");
  finish();
  await expect(exercise.getByRole("button", { name: /Submit/ })).toBeEnabled();
  await expect(exercise.locator(".exercise-pass")).toHaveCount(0);
  await expect(exercise).not.toHaveAttribute("data-solved");
});

test("schema suggestions include allowed tables and alias columns; syntax colors distinguish names", async ({
  page,
}) => {
  const exercise = page.locator('[data-content-block="exercise"]:visible');
  const editor = exercise.locator(".cm-content");
  const setSql = async (value: string) => {
    await editor.click();
    await page.keyboard.press("ControlOrMeta+a");
    await page.keyboard.insertText(value);
  };
  await setSql("SELECT * FROM cus");
  const table = page
    .getByRole("option")
    .filter({ has: page.locator(".cm-completionLabel", { hasText: /^customers$/ }) });
  await expect(table).toBeVisible();
  await expect(table).toContainText("Table");
  await expect(page.getByRole("option").filter({ hasText: /^orders/ })).toHaveCount(0);
  await page.keyboard.press("Tab");
  await expect(editor).toHaveText("SELECT * FROM customers");
  await expect(editor).toBeFocused();

  await setSql("SELECT * FROM customers c WHERE c.");
  await page.keyboard.press("Control+Space");
  await expect(
    page
      .getByRole("option")
      .filter({ has: page.locator(".cm-completionLabel", { hasText: /^customer_id$/ }) }),
  ).toBeVisible();
  await expect(
    page
      .getByRole("option")
      .filter({ has: page.locator(".cm-completionLabel", { hasText: /^email$/ }) }),
  ).toBeVisible();
  await page.screenshot({ path: "/tmp/practice-completions-light.png", animations: "disabled" });
  await page.keyboard.press("Escape");
  await setSql(
    "SELECT COUNT(customer_id), UPPER(name) FROM customers WHERE customer_id > 1 AND name = 'Alex';",
  );
  await expect(editor.locator(".cm-sql-function")).toHaveText(["COUNT", "UPPER"]);
  await expect(editor.locator(".cm-sql-table")).toHaveText(["customers"]);
  const colors = async () =>
    Promise.all([
      editor
        .locator(".cm-sql-function")
        .first()
        .evaluate((el) => getComputedStyle(el).color),
      editor
        .locator(".cm-sql-column")
        .first()
        .evaluate((el) => getComputedStyle(el).color),
      editor
        .locator(".cm-sql-table")
        .first()
        .evaluate((el) => getComputedStyle(el).color),
    ]);
  expect(new Set(await colors()).size).toBe(3);
  await page.screenshot({ path: "/tmp/practice-syntax-light.png", animations: "disabled" });
  await page.getByRole("button", { name: "Chuyển sang giao diện tối" }).click();
  expect(new Set(await colors()).size).toBe(3);
  await page.screenshot({ path: "/tmp/practice-syntax-dark.png", animations: "disabled" });
  await setSql("SELECT * FROM customers c WHERE c.");
  await page.keyboard.press("Control+Space");
  await expect(page.getByRole("listbox")).toBeVisible();
  await page.screenshot({ path: "/tmp/practice-completions-dark.png", animations: "disabled" });
  await page.setViewportSize({ width: 390, height: 844 });
  await exercise.locator(".cm-content").focus();
  await editor.scrollIntoViewIfNeeded();
  await page.keyboard.press("Control+Space");
  await expect(page.getByRole("listbox")).toBeVisible();
  await page.screenshot({ path: "/tmp/practice-completions-mobile.png", animations: "disabled" });
});

test("task, schema and editor stay together without view switches on mobile", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.reload();
  const exercise = page.locator('[data-content-block="exercise"]:visible');
  const editor = exercise.locator(".cm-content");
  await expect(editor).toBeVisible();
  await expect(exercise.locator(".exercise-instructions")).toBeVisible();
  await expect(exercise.getByRole("button", { name: "Đề bài", exact: true })).toHaveCount(0);
  await expect(exercise.getByRole("button", { name: "Viết SQL", exact: true })).toHaveCount(0);
  await editor.click();
  await page.keyboard.press("ControlOrMeta+a");
  await page.keyboard.insertText("SELECT customer_id FROM customers;");
  await page.keyboard.press("ControlOrMeta+End");
  await page.keyboard.insertText(" -- kept");
  await expect(exercise.locator(".exercise-instructions")).toBeVisible();
  await expect(editor).toBeVisible();
  await expect(exercise.getByRole("button", { name: "Schema", exact: true })).toHaveCount(0);
  await expect(exercise.locator(".exercise-schema")).toBeVisible();
  const schema = exercise.locator(".exercise-schema details").first();
  await expect(schema.locator("table")).toBeVisible();
  await schema.locator("summary").click();
  await expect(schema.locator("table")).toBeHidden();
  await schema.locator("summary").click();
  await expect(schema.locator("table")).toBeVisible();
  await exercise.locator(".cm-content").focus();
  await expect(editor).toContainText("-- kept");
  await editor.click();
  await page.keyboard.press("ControlOrMeta+z");
  await expect(editor).not.toContainText("-- kept");
  await page.locator(".workspace-menu summary").click();
  await expect(
    page.locator(".workspace-menu").getByRole("link", { name: "Sandbox" }),
  ).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(page.locator(".workspace-menu")).not.toHaveAttribute("open", "");
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.screenshot({ path: "/tmp/practice-workspace-mobile.png", animations: "disabled" });
});

test("result comparison highlights missing/extra rows and the stepper follows a removed row", async ({
  page,
}) => {
  await page.route("**/api/content/exercise/expected", (route) =>
    route.fulfill({
      json: {
        columns: ["customer_id", "name"],
        rows: [
          [1, "Alex"],
          [2, "Bea"],
        ],
        row_count: 2,
        ordered: false,
      },
    }),
  );
  await page.route("**/api/sql/execute", (route) =>
    route.fulfill({
      json: {
        engine: "postgresql",
        columns: ["customer_id", "name"],
        rows: [
          [1, "Alex"],
          [3, "Cam"],
        ],
        truncated: false,
      },
    }),
  );
  const base = {
    sql: "SELECT customer_id FROM customers WHERE customer_id = 1",
    columns: ["customer_id"],
    rows: [[1], [2]],
    row_status: ["kept", "kept"],
    reasons: [null, null],
    source_names: ["customers"],
    sources: [[1], [2]],
    detail: null,
  };
  await page.route("**/api/steps", (route) => {
    expect(route.request().postDataJSON()).toMatchObject({
      dataset: "sales_orders_v1",
      language: "en",
    });
    return route.fulfill({
      json: {
        steps: [
          { ...base, kind: "from", label: "FROM customers" },
          {
            ...base,
            kind: "where",
            label: "WHERE customer_id = 1",
            row_status: ["kept", "removed"],
            reasons: [null, "customer_id = 1 là FALSE"],
            detail: {
              parts: ["customer_id = 1"],
              combinator: "AND",
              part_values: [[true], [false]],
              results: [true, false],
              exact: true,
            },
          },
          {
            ...base,
            kind: "select",
            label: "SELECT customer_id",
            rows: [[1]],
            row_status: ["kept"],
            sources: [[1]],
            reasons: [null],
            detail: { previous_rows: [1] },
          },
        ],
      },
    });
  });
  await page.reload();
  const exercise = page.locator('[data-content-block="exercise"]:visible');
  await exercise.getByRole("button", { name: "Run SQL", exact: true }).click();
  const rowHeader = exercise.locator('[data-result-side="actual"] thead .comparison-row-number');
  await expect(rowHeader).toHaveText("#");
  await expect(rowHeader).toHaveCSS("font-size", "10px");
  await expect(exercise.locator('[data-result-side="actual"]')).toContainText("2 rows");
  await expect(exercise.locator(".comparison-toolbar")).toHaveCount(0);
  await expect(exercise.locator(".exercise-console [data-result-side='expected']")).toHaveCount(0);
  await expect(exercise.locator(".exercise-brief [data-expected-output]")).toBeVisible();
  await expect(exercise.locator(".exercise-console")).not.toContainText(
    /Của bạn có|Kết quả của bạn|Kết quả mong đợi/,
  );
  await expect(
    exercise.locator('[data-result-side="actual"] tr[data-difference="extra"]'),
  ).toContainText("Cam");
  await expect(
    exercise.locator('[data-result-side="expected"] tr[data-difference="missing"]'),
  ).toContainText("Bea");
  await exercise.locator(".cm-content").focus();
  await page.screenshot({ path: "/tmp/practice-result-comparison.png", animations: "disabled" });
  await exercise.getByRole("button", { name: "View steps", exact: true }).click();
  const dialog = exercise.getByRole("dialog");
  await expect(dialog.locator(".pipeline .step")).toHaveCount(3);
  await dialog.locator(".pipeline .step").nth(1).click();
  await dialog.locator(".result tbody tr.status-removed").click();
  await expect(dialog.locator(".trace-trail")).toContainText("removed at");
  await expect(dialog.locator(".trace-trail")).toContainText("customer_id = 1 là FALSE");
  await page.screenshot({ path: "/tmp/practice-row-trace.png", animations: "disabled" });
  await page.keyboard.press("Escape");
  await exercise.locator(".cm-content").click();
  await page.keyboard.insertText(" ");
  await expect(exercise.locator(".comparison-stale")).toBeVisible();
  await page.setViewportSize({ width: 390, height: 844 });
  await expect(exercise.locator('[data-result-side="actual"]')).toBeVisible();
  await expect(exercise.locator('[data-result-side="expected"]')).toBeVisible();
  await expect(exercise.locator(".comparison-tabs")).toHaveCount(0);
});

test("results scroll, paginate, show all returned rows and expand without losing SQL", async ({
  page,
}) => {
  await page.route("**/api/content/exercise/expected", (route) =>
    route.fulfill({ status: 503, json: {} }),
  );
  await page.route("**/api/sql/execute", (route) =>
    route.fulfill({
      json: {
        engine: "postgresql",
        columns: ["customer_id", "name", "description"],
        rows: Array.from({ length: 120 }, (_, i) => [
          i + 1,
          `Customer ${i + 1}`,
          "Long result value ".repeat(24),
        ]),
        truncated: true,
      },
    }),
  );
  await page.reload();
  const exercise = page.locator('[data-content-block="exercise"]:visible');
  const editor = exercise.locator(".cm-content");
  const source = await editor.innerText();
  await exercise.getByRole("button", { name: "Run SQL", exact: true }).click();
  const results = exercise.locator('[data-result-side="actual"]');
  const scroll = results.getByRole("region", { name: "Results rows", exact: true });
  const size = results.getByRole("combobox", { name: "Rows per page" });
  await expect(results.locator("tbody tr")).toHaveCount(25);
  await expect(results.locator(".result-range")).toHaveText("1–25 of 120");
  expect(await scroll.evaluate((el) => el.scrollHeight > el.clientHeight)).toBe(true);
  expect(await scroll.evaluate((el) => el.scrollWidth > el.clientWidth)).toBe(true);
  await scroll.hover();
  await page.mouse.wheel(0, 500);
  await expect.poll(() => scroll.evaluate((el) => el.scrollTop)).toBeGreaterThan(0);
  await scroll.evaluate((el) => {
    el.scrollLeft = el.scrollWidth;
  });
  expect(await scroll.evaluate((el) => el.scrollLeft)).toBeGreaterThan(0);
  await results.getByRole("button", { name: "Next page", exact: true }).click();
  await expect(results.locator("tbody tr").first().locator("th")).toHaveText("26");
  expect(await scroll.evaluate((el) => el.scrollTop)).toBe(0);
  await size.selectOption("50");
  await expect(results.locator("tbody tr")).toHaveCount(50);
  await size.selectOption("all");
  await expect(results.locator("tbody tr")).toHaveCount(120);
  await expect(results.getByRole("button", { name: "Next page", exact: true })).toBeDisabled();
  await expect(exercise.locator(".result-limit-note")).toContainText("Result limit reached");
  const before = await scroll.boundingBox();
  await results.getByRole("button", { name: "Expand results", exact: true }).click();
  await expect(exercise.locator(".exercise-editor")).toBeHidden();
  expect((await scroll.boundingBox())?.height).toBeGreaterThan((before?.height ?? 0) + 150);
  await page.screenshot({ path: "/tmp/practice-expanded-results.png", animations: "disabled" });
  await scroll.focus();
  await page.keyboard.press("Escape");
  await expect(editor).toBeVisible();
  expect(await editor.innerText()).toBe(source);
  await page.setViewportSize({ width: 390, height: 844 });
  await results.getByRole("button", { name: "Expand results", exact: true }).click();
  await expect(exercise.locator(".exercise-editor")).toBeHidden();
  await scroll.evaluate((el) => {
    el.scrollTop = el.scrollHeight;
  });
  await expect(results.locator("tbody tr").last()).toContainText("Customer 120");
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.screenshot({
    path: "/tmp/practice-expanded-results-mobile.png",
    animations: "disabled",
  });
  await results.getByRole("button", { name: "Restore editor", exact: true }).click();
  await expect(editor).toBeVisible();
});

test("inventory exercise uses outline status icons for wrong answers and completion (spec 051)", async ({
  page,
}) => {
  await page.addInitScript(() => {
    const progress = JSON.parse(localStorage.getItem("sqlstepper.progress") ?? "{}");
    progress.skipped.push("basic-05/quiz");
    localStorage.setItem("sqlstepper.progress", JSON.stringify(progress));
  });
  let correct = false;
  await page.route("**/api/content/exercise/grade", (route) =>
    route.fulfill({
      json: {
        status: correct ? "correct" : "incorrect",
        message: correct ? "Chính xác!" : "Kết quả chưa khớp.",
      },
    }),
  );
  await page.goto("/#/lesson/basic-05/practice");
  const exercise = page.locator('[data-content-block="exercise"]:visible');
  await expect(exercise.getByRole("heading", { name: "Tồn kho sau khi bán" })).toBeVisible();
  await exercise.getByRole("button", { name: /Submit/ }).click();
  const verdict = exercise.locator(".exercise-verdict");
  await expect(verdict).toHaveAttribute("data-grading-status", "incorrect");
  await expect(verdict.locator(".practice-status-icon")).toHaveCount(1);
  await expect(verdict).not.toContainText(/[✅❌✓✕]/u);
  await page.screenshot({ path: "/tmp/practice-inventory-incorrect.png", animations: "disabled" });
  correct = true;
  await exercise.getByRole("button", { name: /Submit/ }).click();
  await expect(verdict).toHaveAttribute("data-grading-status", "correct");
  await expect(exercise.locator(".exercise-tag.done .practice-status-icon")).toHaveCount(1);
  await expect(page.locator(".exercise-deck-head")).toHaveCount(0);
  await page.screenshot({ path: "/tmp/practice-inventory-correct.png", animations: "disabled" });
  await page.getByRole("button", { name: "Chuyển sang giao diện tối" }).click();
  await page.screenshot({ path: "/tmp/practice-inventory-dark.png", animations: "disabled" });
});
