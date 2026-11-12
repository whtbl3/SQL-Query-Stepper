import { expect, test } from "@playwright/test";

const query = `SELECT department_id, COUNT(*) AS total
FROM employees
WHERE salary > 5000
GROUP BY department_id
HAVING COUNT(*) >= 1
ORDER BY total DESC
LIMIT 5`;

test("the workspace has no sidebar and keeps the editor and the keyboard in sync", async ({
  page,
}) => {
  await page.goto("/#/lesson/basic-10/practice");
  await expect(page.getByRole("complementary", { name: "Course schema" })).toHaveCount(0);
  const hint = page.getByRole("button", { name: "Hint", exact: true });
  await hint.click();
  await expect(page.locator(".exercise-hints output")).toBeVisible();
  await expect(hint).toHaveCount(0);
  const editor = page.locator(".cm-content");
  await editor.click();
  await page.keyboard.press("ControlOrMeta+a");
  await page.keyboard.insertText(query);
  await page.getByRole("button", { name: "Run query", exact: true }).click();
  await page.getByRole("button", { name: "Show steps", exact: true }).click();
  const chips = page.locator(".pipeline .step");
  await expect(chips).toHaveCount(7);
  for (const [i, clause] of [
    "FROM",
    "WHERE",
    "GROUP BY",
    "HAVING",
    "SELECT",
    "ORDER BY",
    "LIMIT",
  ].entries()) {
    await expect(chips.nth(i)).toContainText(clause);
  }
  await chips.nth(1).click();
  await expect(page.locator(".cm-order-badge.current")).toHaveText("2");
  await expect(page.locator(".cm-step-main").first()).toContainText("WHERE");
  await expect(page.locator(".result .status-kept").first()).toBeVisible();
  await expect(page.locator(".result tr.status-removed").first()).toBeVisible();
  await page.locator(".player-count").click();
  await page.keyboard.press("ArrowRight");
  await expect(page.locator(".player-count")).toContainText("Step 3/7");
  await expect(page.locator(".group-member").first()).toBeVisible();
  await expect(page.locator(".group-member").first()).toHaveAttribute("data-group", /\d+/);
  await expect(page.locator(".group-legend")).toContainText("Same group");
  await page.screenshot({ path: "/tmp/sql-workspace-group.png", fullPage: true });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await expect(page.locator(".result")).toHaveCSS("animation-name", "none");
  await page.keyboard.press("ArrowLeft");
  await expect(page.locator(".player-count")).toContainText("Step 2/7");
  await page.keyboard.press("Space");
  await expect(page.getByRole("button", { name: "Pause", exact: true })).toBeVisible();
  await expect(page.locator(".player-count")).toContainText("Step 3/7", { timeout: 2500 });
  await page.keyboard.press("Space");
  await expect(page.getByRole("button", { name: "Play", exact: true })).toBeVisible();
  await editor.click();
  await page.keyboard.insertText(" ");
  await expect(page.locator(".cm-order-badge")).toHaveCount(0);
  await page.setViewportSize({ width: 390, height: 844 });
  await expect(page.locator(".lesson-schema")).toHaveCount(0);
  // The original responsive pipeline uses compact buttons with clause tooltips.
  for (let i = 0; i < 7; i++) {
    await expect(chips.nth(i)).toBeVisible();
    await expect(chips.nth(i)).toHaveAttribute(
      "title",
      /FROM|WHERE|GROUP BY|HAVING|SELECT|ORDER BY|LIMIT/,
    );
  }
  const head = page.locator(".unit-head");
  expect(await head.evaluate((el) => el.scrollWidth <= el.clientWidth)).toBe(true);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.screenshot({ path: "/tmp/sql-workspace-mobile.png", fullPage: true });
});

test("a legacy lesson keeps its being-rewritten notice", async ({ page }) => {
  // Basic and Intermediate are file lessons only; a legacy unit being rewritten is Advanced's.
  await page.goto("/#/lesson/advanced-01/learn");
  await expect(page.getByRole("heading", { name: "This lesson is being rewritten" })).toBeVisible();
  await expect(page.locator(".unit-stepper")).toHaveCount(0);
});

// FIXME(Basic/Intermediate file-only path): exercised a legacy Basic unit, now off the
// path; no Basic or Intermediate lesson has this legacy feature any more.
test.fixme("Basic 01 keeps the old layout and the Stepper toggle", async ({ page }) => {
  await page.goto("/#/lesson/basic-07/learn");
  await expect(page.locator(".unit")).not.toHaveClass(/learning-workspace/);
  await expect(page.locator(".unit-stepper")).toBeHidden();
  await expect(page.locator(".learn-contents.rail")).toBeVisible();
  await page.getByRole("button", { name: "Open Sandbox", exact: true }).click();
  await expect(page.locator(".unit-stepper")).toBeVisible();
  const text = await page.locator(".unit-column").boundingBox();
  const stepper = await page.locator(".unit-stepper").boundingBox();
  expect(text).not.toBeNull();
  expect(stepper).not.toBeNull();
  if (!text || !stepper) throw new Error("The lesson or the Stepper is missing");
  expect(stepper.x).toBeGreaterThanOrEqual(text.x + text.width - 1);
  await page.getByRole("button", { name: "Hide Sandbox", exact: true }).click();
  await expect(page.locator(".unit-stepper")).toBeHidden();
  await expect(page.locator(".learn-contents.rail")).toBeVisible();
});
