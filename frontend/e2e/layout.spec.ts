import { type Locator, type Page, expect, test } from "@playwright/test";

/** Run one of the example queries from the empty page (loads the sample tables). */
async function runExample(page: Page, title: string) {
  await page.goto("/sandbox");
  await page
    .getByRole("button", { name: new RegExp(`^${title.replace(/[+]/g, "\\+")}`) })
    .first()
    .click();
  await expect(page.locator(".result")).toBeVisible();
}

async function box(locator: Locator) {
  const b = await locator.boundingBox();
  if (!b) throw new Error("not visible");
  return b;
}

test("the pipeline keeps its height above the player", async ({ page }) => {
  await runExample(page, "JOIN");
  const node = page.locator(".step-node").first();
  await expect(node).toBeVisible();
  expect((await box(node)).height).toBeGreaterThan(28);
  const pipeline = await box(page.locator(".pipeline").first());
  const player = await box(page.locator(".player"));
  expect(pipeline.y + pipeline.height).toBeLessThanOrEqual(player.y + 1);
});

test("a pipeline with groups fits without scrolling sideways", async ({ page }) => {
  await runExample(page, "CTE");
  const groups = page.locator(".pipeline-groups");
  await expect(groups).toBeVisible();
  // The pipeline measures its width once laid out; give it a moment to settle.
  await expect
    .poll(() => groups.evaluate((el) => el.scrollWidth - el.clientWidth), { timeout: 3000 })
    .toBeLessThanOrEqual(1);
  // The main query's steps spread over its box instead of sitting at the left.
  const main = await box(page.locator(".pipeline-group.main"));
  const last = await box(page.locator(".pipeline-group.main .pipeline > li").last());
  expect(main.x + main.width - (last.x + last.width)).toBeLessThan(40);
});

test("row counts and their change stay on one line", async ({ page }) => {
  await runExample(page, "GROUP BY + HAVING");
  for (const count of await page.locator(".step-count").all()) {
    expect((await box(count)).height).toBeLessThan(20);
  }
});

test("the editor sits on the right of the steps on a wide window", async ({ page }) => {
  await runExample(page, "JOIN");
  const editor = await box(page.locator(".editor-pane"));
  const steps = await box(page.locator(".steps-pane"));
  expect(editor.x).toBeGreaterThan(steps.x + steps.width - 1);
});

test("the examples menu opens inside the editor pane", async ({ page }) => {
  await runExample(page, "JOIN");
  await page.getByText("Examples", { exact: true }).click();
  const popover = await box(page.locator(".examples-popover"));
  const pane = await box(page.locator(".editor-pane"));
  expect(popover.x).toBeGreaterThanOrEqual(pane.x - 1);
  expect(popover.x + popover.width).toBeLessThanOrEqual(pane.x + pane.width + 1);
  await expect(page.locator(".examples-popover .example-icon").first()).toBeVisible();
});

test("the tables panel puts the query's tables first", async ({ page }) => {
  await runExample(page, "JOIN");
  await expect(page.locator(".table-section").first()).toHaveText("Used by this query");
  const used = page.locator(".table-tree.in-query .table-name");
  await expect(used).toHaveText(["customers", "orders"]);
  await expect(page.locator(".table-tree.in-query .table-alias").first()).toHaveText("as c");
  await expect(page.locator(".query-tables")).toHaveCount(0);
});

test("playing moves to the next step on its own", async ({ page }) => {
  await runExample(page, "JOIN");
  await page.getByRole("button", { name: "Nhanh" }).click();
  await page.getByRole("button", { name: "Phát" }).click();
  await expect(page.locator(".player-count")).toHaveText(/^2 \//, { timeout: 4000 });
});

for (const width of [1280, 1100]) {
  test(`the CTE pipeline fits at ${width} px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 900 });
    await runExample(page, "CTE");
    const groups = page.locator(".pipeline-groups");
    // The pipeline fits itself once laid out (as in the test above): let it settle.
    await expect
      .poll(() => groups.evaluate((el) => el.scrollWidth - el.clientWidth), { timeout: 3000 })
      .toBeLessThanOrEqual(1);
  });
}

test("a recursive CTE plays round by round", async ({ page }) => {
  await runExample(page, "Recursive CTE");
  await expect(page.locator(".pipeline-group-name", { hasText: "vòng 1 /" })).toBeVisible();
  // Forward through round 1's steps into round 2.
  const title = page.locator(".pipeline-group-name", { hasText: "WITH RECURSIVE" });
  for (let i = 0; i < 8 && !(await title.textContent())?.includes("round 2"); i++) {
    await page.getByRole("button", { name: "Bước sau" }).click();
    await page.waitForTimeout(150);
  }
  await expect(title).toContainText("vòng 2 /");
  await expect(page.locator(".player-row")).toContainText("vòng 2 / 4");
});

test("the iterations step grows round by round", async ({ page }) => {
  await runExample(page, "Recursive CTE");
  const iterations = page.locator(".pipeline .step", { hasText: "ITERATIONS" }).first();
  await iterations.click();
  // Round 1: only round 0's row is found so far, and it is round 1's input.
  await expect(page.locator(".iterations-table tbody.round-group:not(.round-later)")).toHaveCount(
    1,
  );
  await expect(page.locator(".input-tag")).toHaveText("đầu vào của vòng 1");
  await page.locator(".round-strip button", { hasText: "3" }).first().click();
  await expect(page.locator(".input-tag")).toHaveText("đầu vào của vòng 3");
  await expect(page.locator(".iterations-table tbody.round-group:not(.round-later)")).toHaveCount(
    3,
  );
});

test("movements end before the next playing beat", async ({ page }) => {
  await runExample(page, "GROUP BY + HAVING");
  await page.getByRole("button", { name: "Bước sau" }).click();
  // Fast plays a step every 1.5 s; every movement must be over well before.
  await page.waitForTimeout(1000);
  const running = await page.evaluate(
    () => document.getAnimations().filter((a) => a.playState === "running").length,
  );
  expect(running).toBe(0);
});

test("ORDER BY rows move into their sorted places", async ({ page }) => {
  await runExample(page, "JOIN");
  await page.locator(".pipeline .step", { hasText: "ORDER BY" }).first().click();
  // The rows are moving right after the click...
  expect(await page.evaluate(() => document.getAnimations().length)).toBeGreaterThan(0);
  // ...and soon all in their sorted places.
  await expect
    .poll(() => page.evaluate(() => document.getAnimations().length), { timeout: 2000 })
    .toBe(0);
  const ys = await page
    .locator(".result .data tbody tr")
    .evaluateAll((trs) => trs.map((tr) => tr.getBoundingClientRect().top));
  expect(ys).toEqual([...ys].sort((a, b) => a - b));
});

test("nothing moves when the system asks for reduced motion", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await runExample(page, "JOIN");
  await page.locator(".pipeline .step", { hasText: "ORDER BY" }).first().click();
  expect(await page.evaluate(() => document.getAnimations().length)).toBe(0);
});

test("the motion button turns motion on even with reduced motion", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await runExample(page, "JOIN");
  await page.getByRole("button", { name: "Chuyển động giữa các bước" }).click();
  await page.locator(".pipeline .step", { hasText: "ORDER BY" }).first().click();
  expect(await page.evaluate(() => document.getAnimations().length)).toBeGreaterThan(0);
});

test("a pointed window row is clearly lit", async ({ page }) => {
  await runExample(page, "Window");
  await page.locator(".pipeline .step", { hasText: "WINDOW" }).first().click();
  await page.waitForTimeout(1200); // the step's entrance motion
  const row = page.locator(".window-table tbody tr").nth(1);
  await row.hover();
  await expect(row).toHaveClass(/current/);
  await page.waitForTimeout(300); // the colour's short transition
  const alpha = await row.evaluate((tr) => {
    const bg = getComputedStyle(tr.querySelectorAll("td")[3]).backgroundColor;
    const parts = bg.match(/[\d.]+/g) ?? [];
    return parts.length === 4 ? Number(parts[3]) : 1;
  });
  expect(alpha).toBeGreaterThan(0.2);
});

test("a step table that fits scrolls with the pane and shows column kinds", async ({ page }) => {
  await runExample(page, "GROUP BY + HAVING");
  await page.locator(".pipeline .step", { hasText: "ORDER BY" }).first().click();
  const scroll = page.locator(".result-scroll").first();
  await expect(scroll).not.toHaveClass(/wide/);
  expect(await scroll.evaluate((el) => getComputedStyle(el).overflowY)).toBe("visible");
  await expect(page.locator(".result .col-kind").first()).toBeVisible();
  await expect(page.locator(".grid-bar")).toContainText("cột");
});

test("a column can be widened by dragging its header edge", async ({ page }) => {
  await runExample(page, "JOIN");
  await page.waitForTimeout(1200);
  const th = page.locator(".result-scroll > .data thead th").nth(1);
  const start = await box(th);
  const grip = await box(th.locator(".col-resize"));
  await page.mouse.move(grip.x + grip.width / 2, grip.y + grip.height / 2);
  await page.mouse.down();
  await page.mouse.move(grip.x + 120, grip.y + grip.height / 2, { steps: 5 });
  await page.mouse.up();
  expect((await box(th)).width).toBeGreaterThan(start.width + 80);
});

test("a short table's box reaches the bottom with an empty grid", async ({ page }) => {
  await runExample(page, "Recursive CTE");
  await page.waitForTimeout(1200);
  const pane = await box(page.locator(".steps-pane"));
  const card = await box(page.locator(".steps-pane > .result"));
  expect(pane.y + pane.height - (card.y + card.height)).toBeLessThan(48);
  await expect(page.locator(".result-scroll.fill-grid")).toHaveCount(1);
});

test("a join table that fits has no sideways scrollbar", async ({ page }) => {
  await page.setViewportSize({ width: 2400, height: 1000 });
  await runExample(page, "JOIN");
  await page.locator(".pipeline .step", { hasText: "JOIN" }).first().click();
  await page.waitForTimeout(1200);
  const scroll = page.locator(".result-scroll").first();
  await expect(scroll).not.toHaveClass(/wide/);
  // Columns share the whole width.
  const table = await box(page.locator(".result-scroll > .data"));
  expect(table.width).toBeGreaterThan((await box(scroll)).width - 2);
});

test("the wheel over the progress bar moves one step", async ({ page }) => {
  await runExample(page, "Recursive CTE");
  const bar = page.locator(".player-bar");
  await bar.hover();
  await page.mouse.wheel(0, 120);
  await expect(page.locator(".player-count")).toHaveText(/^2 \//);
  await page.mouse.wheel(0, -120);
  await expect(page.locator(".player-count")).toHaveText(/^1 \//);
});

test("an opened group's fold button folds it", async ({ page }) => {
  await runExample(page, "CTE");
  // Go to the main query: the CTE's group folds; open it, then fold it with its button.
  await page.locator(".pipeline-group.main .step").last().click();
  const folded = page.locator(".folded-node button").first();
  await folded.click();
  const fold = page.locator(".pipeline-group-head .fold");
  await expect(fold).toBeVisible();
  await fold.click();
  await expect(page.locator(".folded-node")).toHaveCount(1);
});

test("a table that fits never gets a sideways scrollbar", async ({ page }) => {
  for (const width of [1440, 2300]) {
    await page.setViewportSize({ width, height: 1000 });
    await runExample(page, "Correlated subquery");
    await page.waitForTimeout(1200);
    const scroll = page.locator(".result-scroll").first();
    const { sw, cw } = await scroll.evaluate((el) => ({ sw: el.scrollWidth, cw: el.clientWidth }));
    expect(sw).toBeLessThanOrEqual(cw);
    await expect(scroll).not.toHaveClass(/wide/);
  }
});

test("a folded group's node is centred in its box", async ({ page }) => {
  await runExample(page, "CTE");
  await page.locator(".pipeline-group.main .step").last().click();
  const group = await box(page.locator(".pipeline-group.folded").first());
  const node = await box(page.locator(".pipeline-group.folded .step-node").first());
  const offset = node.x + node.width / 2 - (group.x + group.width / 2);
  expect(Math.abs(offset)).toBeLessThan(4);
});

test("a deleted table can be brought back before the time runs out", async ({ page }) => {
  await runExample(page, "JOIN");
  const products = page.locator(".table-tree summary", { hasText: "products" });
  await products.click();
  await page
    .locator(".table-tree li", { hasText: "products" })
    .getByRole("button", { name: "Delete" })
    .click();
  await expect(page.locator(".toast")).toContainText("Deleted products");
  await expect(page.locator(".table-tree .table-name", { hasText: "products" })).toHaveCount(0);
  await page.locator(".toast").getByRole("button", { name: "Undo" }).click();
  await expect(page.locator(".toast")).toHaveCount(0);
  await expect(page.locator(".table-tree .table-name", { hasText: "products" })).toHaveCount(1);
});

test("without undo the table is deleted when the time is up", async ({ page, request }) => {
  await runExample(page, "JOIN");
  await page.locator(".table-tree summary", { hasText: "payments" }).click();
  await page
    .locator(".table-tree li", { hasText: "payments" })
    .getByRole("button", { name: "Delete" })
    .click();
  await expect(page.locator(".toast")).toHaveCount(0, { timeout: 9000 });
  const names = (
    (await (await request.get("/api/tables")).json()).tables as { name: string }[]
  ).map((t) => t.name);
  expect(names).not.toContain("payments");
});

test("the undo time bar runs with motion on and off", async ({ page }) => {
  for (const reduced of [false, true]) {
    await page.emulateMedia({ reducedMotion: reduced ? "reduce" : "no-preference" });
    await runExample(page, "JOIN");
    await page.locator(".table-tree summary", { hasText: "products" }).click();
    await page
      .locator(".table-tree li", { hasText: "products" })
      .getByRole("button", { name: "Delete" })
      .click();
    const bar = page.locator(".toast-timer");
    const first = (await bar.boundingBox())?.width ?? 0;
    await page.waitForTimeout(1500);
    const later = (await bar.boundingBox())?.width ?? 0;
    expect(later).toBeLessThan(first - 10);
    await page.locator(".toast").getByRole("button", { name: "Undo" }).click();
  }
});

test("a diagram part filters the table, and the diagram can be hidden", async ({ page }) => {
  await runExample(page, "GROUP BY + HAVING");
  await page.locator(".pipeline .step", { hasText: "WHERE" }).first().click();
  await page.waitForTimeout(800);
  await expect(page.locator(".diagram-sieve")).toBeVisible();
  const table = page.locator(".result-scroll > .data tbody tr");
  const all = await table.count();
  await page.locator(".sieve-false").click();
  await expect(page.locator(".filter-bar")).toContainText("FALSE");
  expect(await table.count()).toBeLessThan(all);
  await page.locator(".filter-bar").getByRole("button", { name: "Hiện tất cả" }).click();
  expect(await table.count()).toBe(all);
  await page.getByRole("button", { name: "Sơ đồ" }).click();
  await expect(page.locator(".diagrams")).toHaveCount(0);
  await page.getByRole("button", { name: "Sơ đồ" }).click();
  await expect(page.locator(".diagrams")).toHaveCount(1);
});

test("a join step shows a Venn whose middle filters to the matched pairs", async ({ page }) => {
  await runExample(page, "JOIN");
  await page.locator(".pipeline .step", { hasText: "JOIN" }).first().click();
  await page.waitForTimeout(800);
  await page.locator(".venn-part.both").click();
  const rows = page.locator(".result-scroll > .data tbody tr");
  await expect(rows).toHaveCount(9);
});

test("a row can be followed through the steps until WHERE removes it", async ({ page }) => {
  await runExample(page, "GROUP BY + HAVING");
  await page.locator(".pipeline .step", { hasText: "WHERE" }).first().click();
  const removed = page.locator(".result-scroll > .data tbody tr.status-removed").first();
  await removed.click();
  const trail = page.locator(".trace-trail");
  await expect(trail).toBeVisible();
  await expect(trail.locator(".trace-end")).toContainText("bị loại ở WHERE");
  await expect(page.locator(".pipeline .traced").first()).toBeVisible();
  // Back in FROM the same row is marked.
  await trail.getByRole("button", { name: /FROM/ }).first().click();
  await expect(page.locator(".result-scroll > .data tbody tr.traced")).toHaveCount(1);
  await page.keyboard.press("Escape");
  await expect(trail).toHaveCount(0);
});

test("the editor numbers each clause in run order; a badge goes to its step", async ({ page }) => {
  await runExample(page, "GROUP BY + HAVING");
  const badges = page.locator(".cm-order-badge");
  // The numbers are off until Order turns them on.
  await expect(badges).toHaveCount(0);
  await page.getByRole("button", { name: "Thứ tự", exact: true }).click();
  await expect(badges.first()).toHaveText("6");
  await expect(badges.nth(1)).toHaveText("1");
  await badges.nth(1).click();
  await expect(page.locator(".pipeline li.current .step-keyword")).toContainText("FROM");
  await expect(page.locator(".cm-order-badge.current")).toHaveText("1");
  // The numbers are not part of the query.
  await page.context().grantPermissions(["clipboard-read", "clipboard-write"]);
  await page.locator(".cm-content").click();
  await page.keyboard.press("ControlOrMeta+a");
  await page.keyboard.press("ControlOrMeta+c");
  const copied = await page.evaluate(() => navigator.clipboard.readText());
  expect(copied.startsWith("SELECT c.city")).toBe(true);
  await page.getByRole("button", { name: "Thứ tự", exact: true }).click();
  await expect(badges).toHaveCount(0);
  await page.getByRole("button", { name: "Thứ tự", exact: true }).click();
  await expect(badges).not.toHaveCount(0);
  // An edit takes them away until the next run.
  await page.locator(".cm-content").click();
  await page.keyboard.press("End");
  await page.keyboard.type(" ");
  await expect(badges).toHaveCount(0);
});

test("a traced join row lights its pair in both inputs without pointing", async ({ page }) => {
  await runExample(page, "GROUP BY + HAVING");
  await page.locator(".pipeline .step", { hasText: "JOIN" }).first().click();
  await page.locator(".result-scroll > .data tbody tr").nth(1).click();
  await page.mouse.move(0, 0);
  await expect(page.locator(".join-inputs tbody tr.highlighted")).toHaveCount(2);
});

test("the Meaning panel gives the purpose and one sentence per step", async ({ page }) => {
  await runExample(page, "GROUP BY + HAVING");
  const panel = page.locator(".meaning");
  await expect(panel.locator(".meaning-summary")).toContainText("Với mỗi city");
  await expect(panel.locator(".meaning-steps li")).toHaveCount(7);
  // Pointing at a sentence lights its SQL; clicking it goes to its step.
  const having = panel.locator(".meaning-steps button", { hasText: "Giữ những nhóm" });
  await having.hover();
  await expect(page.locator(".cm-step-main").first()).toContainText("HAVING");
  await having.click();
  await expect(page.locator(".pipeline li.current .step-keyword")).toContainText("HAVING");
  // An edit marks the text as out of date.
  await page.locator(".cm-content").click();
  await page.keyboard.press("End");
  await page.keyboard.type(" ");
  await expect(panel).toHaveClass(/stale/);
});

test("below 1280 px the tables panel is a drawer", async ({ page }) => {
  await page.setViewportSize({ width: 1024, height: 768 });
  await runExample(page, "GROUP BY + HAVING");
  await expect(page.locator(".sidebar")).toHaveCount(0);
  await page.getByRole("button", { name: "Show tables panel" }).click();
  await expect(page.locator(".sidebar")).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(page.locator(".sidebar")).toHaveCount(0);
});

test("in one column the editor and the meaning keep their height", async ({ page }) => {
  await page.setViewportSize({ width: 900, height: 800 });
  await runExample(page, "GROUP BY + HAVING");
  expect((await box(page.locator(".sql-editor"))).height).toBeGreaterThan(150);
  expect((await box(page.locator(".meaning-summary"))).height).toBeGreaterThan(40);
  // The steps' sentences fold away until asked for.
  await expect(page.locator(".meaning-steps")).toBeHidden();
  await page.getByRole("button", { name: /Mỗi bước làm gì/ }).click();
  await expect(page.locator(".meaning-steps")).toBeVisible();
});

test("a phone does not scroll sideways and the examples fit the screen", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await runExample(page, "GROUP BY + HAVING");
  await expect
    .poll(() =>
      page.evaluate(
        () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
      ),
    )
    .toBeLessThanOrEqual(1);
  await page.locator(".examples-menu summary").click();
  const sheet = await box(page.locator(".examples-popover"));
  expect(sheet.x).toBeGreaterThanOrEqual(0);
  expect(sheet.x + sheet.width).toBeLessThanOrEqual(390);
  expect(sheet.y + sheet.height).toBeLessThanOrEqual(844);
});

test("a table can be built in the grid with a type per column", async ({ page }) => {
  await page.goto("/sandbox");
  await page.getByRole("button", { name: "Add tables" }).first().click();
  await page.getByRole("button", { name: "Build a table" }).click();
  await page.getByPlaceholder("e.g. orders").last().fill("visits");
  await page.getByLabel("Name of column 1").fill("visit_id");
  await page.getByLabel("Name of column 2").fill("code");
  await page.getByLabel("Name of column 3").fill("visited_on");
  const cell = (r: number, c: number) => page.locator(`[data-cell="${r}:${c}"]`);
  await cell(0, 0).fill("1");
  await cell(0, 1).fill("007");
  await cell(0, 2).fill("2024-01-05");
  await cell(1, 0).fill("2");
  await cell(1, 1).fill("042");
  await cell(1, 2).fill("2024-02-31");
  await page.getByLabel("Type of column code").selectOption("text");
  await page.getByLabel("Type of column visited_on").selectOption("date");
  // A cell that does not fit its type is marked and named.
  await expect(page.locator(".builder .field-problem")).toContainText("'2024-02-31' is not a date");
  await cell(1, 2).fill("2024-02-28");
  await page.getByRole("button", { name: "Add table", exact: true }).click();
  await expect(page.locator(".sidebar")).toContainText("visits");
  // Text kept the leading zeros.
  await page.locator(".cm-content").click();
  await page.keyboard.press("ControlOrMeta+a");
  await page.keyboard.type("SELECT code FROM visits");
  await page.keyboard.press("ControlOrMeta+Enter");
  await expect(page.locator(".result-scroll > .data tbody")).toContainText("007");
});

test("deleting tables one after another keeps an undo for each", async ({ page, request }) => {
  await runExample(page, "JOIN");
  for (const name of ["products", "payments"]) {
    await page.locator(".table-tree summary", { hasText: name }).click();
    await page
      .locator(".table-tree li", { hasText: name })
      .getByRole("button", { name: "Delete" })
      .click();
  }
  await expect(page.locator(".toast")).toHaveCount(2);
  // Undo the first one only: the second still runs out.
  await page
    .locator(".toast", { hasText: "products" })
    .getByRole("button", { name: "Undo" })
    .click();
  await expect(page.locator(".table-tree .table-name", { hasText: "products" })).toHaveCount(1);
  await expect(page.locator(".toast")).toHaveCount(0, { timeout: 9000 });
  const names = (
    (await (await request.get("/api/tables")).json()).tables as { name: string }[]
  ).map((t) => t.name);
  expect(names).toContain("products");
  expect(names).not.toContain("payments");
});

test("a local model's wording of the purpose replaces the rules' when it passes", async ({
  page,
}) => {
  await page.route("**/api/llm", (route) =>
    route.fulfill({ json: { available: true, model: "test-model" } }),
  );
  await page.route("**/api/meaning/natural", (route) =>
    route.fulfill({
      json: {
        text: "Cities with more than 100 in paid orders, biggest first.",
        model: "test-model",
      },
    }),
  );
  await runExample(page, "GROUP BY + HAVING");
  // Off on every visit (spec 043): the rules' wording until it is switched on.
  const switcher = page.getByRole("button", { name: "Diễn đạt tự nhiên" });
  await expect(switcher).toHaveAttribute("aria-pressed", "false");
  await expect(page.locator(".natural-note")).toHaveCount(0);
  await switcher.click();
  const summary = page.locator(".meaning-summary");
  await expect(summary).toHaveText("Cities with more than 100 in paid orders, biggest first.");
  await expect(page.locator(".natural-note")).toContainText("Mục đích do test-model viết");
  // Off: the rules' wording only.
  await switcher.click();
  await expect(page.locator(".natural-note")).toHaveCount(0);
  // Not remembered: a new visit starts off again.
  await switcher.click();
  await page.reload();
  await runExample(page, "GROUP BY + HAVING");
  await expect(page.getByRole("button", { name: "Diễn đạt tự nhiên" })).toHaveAttribute(
    "aria-pressed",
    "false",
  );
});

test("the local model can word the purpose in Vietnamese", async ({ page }) => {
  await page.route("**/api/llm", (route) =>
    route.fulfill({ json: { available: true, model: "test-model" } }),
  );
  const asked: string[] = [];
  await page.route("**/api/meaning/natural", (route) => {
    const language = route.request().postDataJSON().language as string;
    asked.push(language);
    route.fulfill({
      json: {
        text: language === "vi" ? "Các thành phố có đơn đã trả trên 100." : "Cities over 100.",
        model: "test-model",
      },
    });
  });
  await runExample(page, "GROUP BY + HAVING");
  await page.getByRole("button", { name: "Diễn đạt tự nhiên" }).click();
  await expect(page.locator(".meaning-summary")).toHaveText("Cities over 100.");
  await page.getByRole("button", { name: "VI", exact: true }).click();
  await expect(page.locator(".meaning-summary")).toHaveText(
    "Các thành phố có đơn đã trả trên 100.",
  );
  expect(asked).toEqual(["en", "vi"]);
});

test("the right pane splits up and down, each part scrolling on its own", async ({ page }) => {
  await runExample(page, "GROUP BY + HAVING");
  const pane = page.locator(".editor-pane");
  // The pane itself never scrolls: no scrollbar inside a scrollbar.
  expect(await pane.evaluate((el) => el.scrollHeight - el.clientHeight)).toBeLessThanOrEqual(1);
  const editor = page.locator(".editor-pane > .editor");
  const before = (await box(editor)).height;
  const split = await box(page.locator(".pane-split"));
  await page.mouse.move(split.x + split.width / 2, split.y + split.height / 2);
  await page.mouse.down();
  await page.mouse.move(split.x + split.width / 2, split.y - 120, { steps: 5 });
  await page.mouse.up();
  expect((await box(editor)).height).toBeLessThan(before - 80);
  // The examples open below their button, inside the window.
  await page.locator(".examples-menu summary").click();
  const button = await box(page.locator(".examples-menu summary"));
  const menu = await box(page.locator(".examples-popover"));
  expect(menu.y).toBeGreaterThan(button.y);
  expect(menu.y + menu.height).toBeLessThanOrEqual(900);
});

test("the examples open where they fit, even with a tall editor", async ({ page }) => {
  await page.setViewportSize({ width: 1500, height: 800 });
  await runExample(page, "GROUP BY + HAVING");
  const split = await box(page.locator(".pane-split"));
  await page.mouse.move(split.x + 50, split.y + 5);
  await page.mouse.down();
  await page.mouse.move(split.x + 50, 700, { steps: 5 });
  await page.mouse.up();
  await page.locator(".examples-menu summary").click();
  const menu = await box(page.locator(".examples-popover"));
  const pane = await box(page.locator(".editor-pane"));
  // Little room below the bar: it opens above, inside the pane and the window.
  expect(menu.y).toBeGreaterThanOrEqual(pane.y);
  expect(menu.y + menu.height).toBeLessThanOrEqual(800);
  await expect(page.locator(".examples-popover .example").first()).toBeVisible();
});

test("an example reloads a changed sample table and the new examples run", async ({
  page,
  request,
}) => {
  await runExample(page, "JOIN");
  // Someone changes the sample customers: one row only.
  await request.post("/api/tables", {
    data: { default_name: "customers", markdown: "| customer_id | name |\n|---|---|\n| 1 | X |" },
  });
  await page.reload();
  await page.locator(".examples-menu summary").click();
  await page
    .locator(".examples-popover")
    .getByRole("button", { name: /^RFM segments/ })
    .click();
  await expect(page.locator(".result")).toBeVisible();
  const tables = (await (await request.get("/api/tables")).json()).tables as {
    name: string;
    rows: unknown[];
  }[];
  expect(tables.find((t) => t.name === "customers")?.rows.length).toBe(6);
  expect(tables.map((t) => t.name)).toEqual(expect.arrayContaining(["sales", "customer_rfm"]));
  await expect(page.locator(".meaning-summary")).toContainText("segment");
});

test("the SELECT step draws its columns: kept, dropped and computed (spec 041)", async ({
  page,
}) => {
  await runExample(page, "JOIN");
  await page.locator(".cm-content").click();
  await page.keyboard.press("ControlOrMeta+a");
  await page.keyboard.type(
    "SELECT c.name, o.amount * 2 AS twice FROM customers c JOIN orders o ON o.customer_id = c.customer_id",
  );
  await page.getByRole("button", { name: "Chạy câu lệnh" }).click();
  await expect(page.locator(".pipeline")).toContainText("twice");
  await page.locator(".pipeline .step", { hasText: "SELECT" }).last().click();
  const diagram = page.locator(".column-diagram");
  await expect(diagram).toBeVisible();
  await expect(diagram.locator(".col-chip.dropped")).toHaveCount(6);
  await expect(diagram.locator(".col-chip.kind-computed")).toContainText("o.amount * 2");
  await expect(diagram.locator(".column-line")).toHaveCount(2);
  await expect(diagram).toHaveAttribute(
    "aria-label",
    /2 of 8 columns selected, 1 computed: twice from o.amount/,
  );

  // Pointing at an output lights the column it reads and the same column in the table.
  await diagram.locator(".col-chip.out", { hasText: "twice" }).hover();
  await expect(
    diagram.locator(".col-chip.lit .col-chip-name").getByText("o.amount", { exact: true }),
  ).toHaveCount(1);
  await expect(page.locator(".data th.col-lit")).toContainText("twice");

  // The dropped columns join the table on request, struck through, and stay on.
  await page.getByLabel("Hiện các cột bị bỏ").check();
  await expect(page.locator(".data th.extra.dropped")).toHaveCount(6);
  await page.reload();
  await expect(page.getByLabel("Hiện các cột bị bỏ")).toHaveCount(0);
  expect(await page.evaluate(() => localStorage.getItem("sqlstepper.dropped-columns"))).toBe("on");

  // The Diagram switch hides it with the other diagrams.
  await runExample(page, "JOIN");
  await page.locator(".pipeline .step", { hasText: "SELECT" }).last().click();
  await page.getByRole("button", { name: "Sơ đồ" }).click();
  await expect(page.locator(".column-diagram")).toHaveCount(0);
  await page.getByRole("button", { name: "Sơ đồ" }).click();
  await expect(page.locator(".column-diagram")).toBeVisible();
});

test("the SELECT diagram fits beside a lesson", async ({ page }) => {
  // Measured at rest: the step's slide-in moves it sideways while it plays.
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/#/lesson/basic-04/learn");
  await page.getByRole("button", { name: "Mở Sandbox" }).click();
  // Beside a lesson a run shows its result first; the steps open on request (spec 049).
  await page.locator(".unit-stepper").getByRole("button", { name: "Xem từng bước" }).click();
  await expect(page.locator(".unit-stepper .result")).toBeVisible();
  await page.locator(".unit-stepper").getByRole("button", { name: "Bước sau" }).click();
  const diagram = page.locator(".unit-stepper .column-diagram");
  await expect(diagram).toBeVisible();
  const pane = await box(page.locator(".unit-stepper"));
  const picture = await box(diagram);
  expect(picture.x + picture.width).toBeLessThanOrEqual(pane.x + pane.width + 1);
  await expect(diagram.locator(".col-chip.dropped").first()).toContainText("customer_id");
});

test("the run order and the player stay in view while the step's table scrolls", async ({
  page,
}) => {
  await page.setViewportSize({ width: 1440, height: 560 });
  await runExample(page, "JOIN");
  await page.locator(".pipeline .step", { hasText: "LEFT JOIN" }).first().click();
  const pane = page.locator(".steps-pane");
  await pane.evaluate((el) => el.scrollTo(0, el.scrollHeight));
  await expect.poll(() => pane.evaluate((el) => el.scrollTop)).toBeGreaterThan(100);
  const top = (await box(pane)).y;
  const track = await box(page.locator(".steps-track"));
  expect(Math.abs(track.y - top)).toBeLessThan(2);
  await expect(page.locator(".player")).toBeInViewport();

  // Beside a lesson the whole column scrolls; the run order sticks to its top too. A long,
  // narrow table (24 months, 4 columns) scrolls with the column.
  await page.goto("/#/lesson/basic-04/learn");
  await page.getByRole("button", { name: "Chạy trong Sandbox" }).last().click();
  await page.locator(".unit-stepper").getByRole("button", { name: "Xem từng bước" }).click();
  await expect(page.locator(".unit-stepper .result")).toBeVisible();
  // Spec 050: the lesson and Stepper share the center scroll area.
  const column = page.locator(".unit-body");
  await column.evaluate((el) => el.scrollTo(0, el.scrollHeight));
  await expect.poll(() => column.evaluate((el) => el.scrollTop)).toBeGreaterThan(100);
  const columnTop = (await box(column)).y;
  const lessonTrack = await box(page.locator(".unit-stepper .steps-track"));
  expect(Math.abs(lessonTrack.y - columnTop)).toBeLessThan(2);
  await expect(page.locator(".unit-stepper .player")).toBeInViewport();
  // A table that scrolls with the column keeps its heads just under the track.
  // The result's entrance settles within 200ms; measure its sticky header after it settles.
  await expect
    .poll(async () => {
      const head = await box(
        page
          .locator(".unit-stepper .steps-pane > .result > .result-scroll:not(.wide) > .data th")
          .first(),
      );
      const track = await box(page.locator(".unit-stepper .steps-track"));
      return Math.abs(head.y - track.y - track.height);
    })
    .toBeLessThan(4);
});
