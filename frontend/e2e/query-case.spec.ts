import { expect, test } from "@playwright/test";
test.use({ storageState: { cookies: [], origins: [] } });
test("the Home Sandbox steps on its own, each step can be clicked, it speaks English and its SQL is read-only", async ({
  page,
}) => {
  await page.emulateMedia({ reducedMotion: "no-preference" });
  const tables = await (await page.request.get("/api/tables")).json();
  // The chalk colours below are the dark theme's board.
  await page.addInitScript(() => localStorage.setItem("chalkline.theme", "dark"));
  await page.goto("/");
  const sandbox = page.getByRole("region", { name: "Sandbox" });
  const rows = sandbox.locator(".result .data tbody tr");
  const active = sandbox.locator('.pipeline [aria-current="step"] .step-keyword');
  const examples = sandbox.locator(".examples-menu summary");
  const popover = sandbox.locator(".examples-popover");
  await expect(active).toContainText("FROM");
  await expect(active).toContainText("WHERE");
  await expect(sandbox.locator(".status-removed").filter({ hasText: "Binh" })).toBeVisible();
  await expect(active).toContainText("SELECT");
  await expect(rows).toHaveCount(2);
  await expect(rows.first()).toContainText("An");
  await expect(rows.last()).toContainText("Chi");
  // Only the query is read-only; the steps and the player answer to the reader.
  await expect(
    sandbox.locator(".home-sandbox-query").locator("textarea, [contenteditable=true]"),
  ).toHaveCount(0);
  await sandbox.getByRole("button", { name: "First step" }).click();
  await expect(active).toContainText("FROM");
  await expect(sandbox.locator(".result-summary")).toContainText("Read 6 rows from customers.");
  await sandbox.locator(".pipeline button").last().click();
  await expect(active).toContainText("SELECT");
  await expect(sandbox.locator(".cm-lineNumbers")).toBeVisible();
  await examples.click();
  await expect(popover.getByRole("button")).toHaveCount(10);
  await examples.press("Escape");
  await expect(popover).toBeHidden();
  await page.emulateMedia({ reducedMotion: "reduce" });
  for (const [example, column] of [
    [/^JOIN /, "amount"],
    [/^GROUP BY/, "total"],
    [/^Window/, "salary_rank"],
  ] as const) {
    await examples.click();
    await popover.getByRole("button", { name: example }).click();
    await expect(popover).toBeHidden();
    await expect(examples).toBeFocused();
    await expect(sandbox.getByRole("columnheader", { name: column })).toBeVisible();
    if (column === "amount") {
      await expect(sandbox.locator(".result-note")).toHaveCSS(
        "background-color",
        "rgb(23, 26, 52)",
      );
      await expect(sandbox.locator(".result-note")).toHaveCSS("color", "rgb(248, 250, 252)");
    }
  }
  expect(await (await page.request.get("/api/tables")).json()).toEqual(tables);
  await expect(page.locator("iframe")).toHaveCount(0);
  await page.getByRole("link", { name: "Try the Sandbox" }).click();
  await expect(page).toHaveURL(/\/sandbox$/);
  await expect(page.getByRole("heading", { name: "Sandbox" })).toBeVisible();
});

test("the Sandbox run bar fits the editor on desktop and phone", async ({ page }) => {
  await page.goto("/sandbox");
  await page.getByRole("button", { name: /^JOIN/ }).first().click();
  for (const width of [1440, 1100, 768, 390]) {
    await page.setViewportSize({ width, height: 900 });
    const bar = page.locator(".editor-bar");
    await expect(bar.getByRole("button", { name: "Run query", exact: true })).toBeVisible();
    expect(
      await bar.evaluate((el) => {
        const parent = el.getBoundingClientRect();
        const items = [...el.querySelectorAll(":scope > button, :scope > .hint, summary")].map(
          (node) => node.getBoundingClientRect(),
        );
        return (
          items.every(
            (r) =>
              r.left >= parent.left &&
              r.right <= parent.right + 1 &&
              r.top >= parent.top &&
              r.bottom <= parent.bottom + 1,
          ) &&
          items.every((a, i) =>
            items
              .slice(i + 1)
              .every(
                (b) =>
                  a.right <= b.left + 1 ||
                  b.right <= a.left + 1 ||
                  a.bottom <= b.top + 1 ||
                  b.bottom <= a.top + 1,
              ),
          )
        );
      }),
    ).toBe(true);
    const examples = page.locator(".examples-menu summary");
    const popover = page.locator(".examples-popover");
    await examples.click();
    await expect(popover).toBeVisible();
    await examples.press("Escape");
    await expect(popover).toBeHidden();
  }
  await page.screenshot({ path: "/tmp/sandbox-responsive.png", fullPage: true });
});

test("the standalone Sandbox drops the purpose and still runs the examples", async ({ page }) => {
  await page.goto("/#/sandbox");
  await page.getByRole("button", { name: /^JOIN/ }).first().click();
  await expect(page.locator(".result")).toBeVisible();
  await expect(page.locator(".meaning, .natural-toggle, .pane-split")).toHaveCount(0);
  await expect(page.locator(".editor-pane")).toHaveClass(/solo/);
});
