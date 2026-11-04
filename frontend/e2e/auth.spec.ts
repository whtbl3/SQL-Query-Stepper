import { expect, test } from "@playwright/test";

/** Sign-in (spec 043), from a browser that has never signed in. */
test.use({ storageState: { cookies: [], origins: [] } });

test("every screen asks to sign in first, the sandbox too", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Sign in to Stepwise" })).toBeVisible();
  await expect(page.locator(".learn-bar")).toHaveCount(0);
  await page.goto("/sandbox");
  await expect(page.getByRole("heading", { name: "Sign in to Stepwise" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "SQL Query Stepper" })).toHaveCount(0);
});

test("a wrong password says so and stays on the sign-in screen", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Name").fill("admin");
  await page.getByLabel("Password").fill("nope");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("alert")).toHaveText("Wrong name or password");
  await expect(page.getByRole("heading", { name: "Sign in to Stepwise" })).toBeVisible();
});

test("admin / admin opens Home; signing out closes it and the API", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Name").fill("admin");
  await page.getByLabel("Password").fill("admin");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("heading", { name: "Learn SQL one clause at a time" })).toBeVisible();
  await page.getByRole("button", { name: "Sign out" }).click();
  await expect(page.getByRole("heading", { name: "Sign in to Stepwise" })).toBeVisible();
  const api = await page.request.get("/api/tables");
  expect(api.status()).toBe(401);
});
