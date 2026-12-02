import { expect, test } from "@playwright/test";

// Spec 063: Premium content is locked on the server and in the page; the shared account
// (and the owner) opens everything. Redeeming a code needs a Google account, which the
// browser tests have not: the backend tests cover it (test_premium.py, test_premium_api.py).
test.use({ storageState: { cookies: [], origins: [] } });

const signIn = (page: import("@playwright/test").Page) =>
  page.request.post("/api/session", { data: { name: "admin", password: "admin" } });

test("Signed out: a Premium problem and exercise show the gate; the library marks them", async ({
  page,
}) => {
  await page.goto("/#/practice/interviews");
  // The library is paged (2026-12-02): find the problem first.
  await page.getByRole("searchbox").fill("pay bands");
  const row = page.locator(".iv-rows li", { hasText: "Top two pay bands per department" });
  await expect(row.locator(".pm-lock")).toHaveText("Premium");
  await page.goto("/#/practice/interviews/department-top-two");
  await expect(
    page.getByRole("heading", { name: "This problem is part of Premium" }),
  ).toBeVisible();
  await expect(page.locator(".pm-gate")).toContainText("390.000đ");
  await expect(page.locator(".exercise-editor")).toHaveCount(0);
  // A free problem opens as before.
  await page.goto("/#/practice/interviews/paid-revenue");
  await expect(page.locator(".exercise-editor")).toBeVisible();
  await page.goto("/#/practice/modeling/ecommerce-star");
  await expect(
    page.getByRole("heading", { name: "This exercise is part of Premium" }),
  ).toBeVisible();
  // The answers stay on the server.
  const solution = await page.request.get("/api/interviews/department-top-two/solution");
  expect(solution.status()).toBe(402);
});

test("The pricing page: plans, student prices, early supporters, Redeem", async ({ page }) => {
  await page.goto("/#/pricing");
  await expect(page.getByRole("heading", { name: /Learn free, go Premium/ })).toBeVisible();
  const premium = page.locator(".pm-premium");
  await expect(premium).toContainText("149.000đ");
  await expect(premium).toContainText("990.000đ");
  await page.getByRole("button", { name: "Student" }).click();
  await expect(premium).toContainText("590.000đ");
  await expect(premium).toContainText("100 of 100 places left");
  await expect(page.getByRole("button", { name: "Payment coming soon" })).toBeDisabled();
  // Signed out, redeeming asks for a Google sign-in.
  await expect(premium.getByRole("link", { name: "Sign in with Google" })).toBeVisible();
});

test("The shared account opens Premium: a problem, an exercise, a lesson's text", async ({
  page,
}) => {
  await signIn(page);
  await page.goto("/#/practice/interviews/department-top-two");
  await expect(page.locator(".exercise-editor")).toBeVisible();
  await expect(page.locator(".pm-gate")).toHaveCount(0);
  await page.goto("/#/practice/modeling/ecommerce-star");
  await expect(page.locator(".pm-gate")).toHaveCount(0);
  await expect(page.locator(".modeling-head h1")).toBeVisible();
  await page.goto("/#/lesson/sql-intermediate-inner-join");
  await expect(page.locator(".pm-gate")).toHaveCount(0);
  await expect(page.getByRole("heading", { name: /Primary and foreign keys/ })).toBeVisible();
});
