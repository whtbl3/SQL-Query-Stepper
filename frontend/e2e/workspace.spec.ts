import { expect, test } from "@playwright/test";

test("a legacy lesson keeps its being-rewritten notice", async ({ page }) => {
  // Basic and Intermediate are file lessons only; a legacy unit being rewritten is Advanced's.
  await page.goto("/#/lesson/advanced-01/learn");
  await expect(page.getByRole("heading", { name: "This lesson is being rewritten" })).toBeVisible();
  await expect(page.locator(".unit-stepper")).toHaveCount(0);
});
