import { expect, test } from "@playwright/test";

/** The Data Engineer track (spec 066): levels, a question checked on the server, the answer
 *  behind chalk (the shared account opens it free). */
test("the track lists levels, checks an answer and opens its explanation", async ({ page }) => {
  await page.goto("/#/practice/data-engineer");
  // In English, whatever an earlier test chose.
  await page
    .getByRole("group", { name: "Content language" })
    .getByRole("button", { name: "EN" })
    .click();
  await expect(page.getByRole("tab", { name: /Junior/ })).toBeVisible();
  await page.getByRole("tab", { name: /Senior/ }).click();
  await expect(page.getByRole("tab", { name: /Senior/ })).toHaveAttribute("aria-selected", "true");
  await page.getByRole("tab", { name: /Junior/ }).click();
  await page.getByRole("button", { name: "Ordering" }).click();
  const first = page.locator(".de-topic a").first();
  await first.click();
  await expect(page).toHaveURL(/#\/practice\/data-engineer\/de-order-/);
  // Shown out of order: checking as shown is never right, and says how many are in place.
  await page.getByRole("button", { name: "Check" }).click();
  await expect(page.locator("[data-grading-status]")).toContainText("Not quite");
  await expect(page.locator("[data-grading-status]")).toContainText(/in place/);
  // The shared account opens the answer without chalk.
  await page.getByRole("button", { name: "Show answer" }).click();
  await expect(page.locator(".de-explain ol li")).not.toHaveCount(0);
});
