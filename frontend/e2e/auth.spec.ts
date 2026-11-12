import { expect, test } from "@playwright/test";

/** Sign-in (spec 043, changed 2026-11-04), from a browser that has never signed in: only
 *  Intermediate and Advanced lessons ask for it. */
test.use({ storageState: { cookies: [], origins: [] } });

const SIGN_IN = { name: "Sign in to Chalkline" };

test("Home, a Basic lesson and the sandbox open without signing in", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Learn data. See how it works." })).toBeVisible();
  await expect(page.getByRole("button", { name: "Sign in" })).toBeVisible();
  // No activity card for nobody.
  await expect(page.locator(".activity-card")).toHaveCount(0);
  await page.getByRole("button", { name: "Sign in" }).click();
  await page.getByLabel("Name").fill("admin");
  await page.getByLabel("Password").fill("admin");
  await page.locator(".sign-in-form").getByRole("button", { name: "Sign in" }).click();
  // Signed in for the first time: choose a course, without empty activity statistics.
  await expect(page.getByRole("heading", { name: "Pick a course to start" })).toBeVisible();
  await expect(page.locator(".activity-card")).toHaveCount(0);
  await page.getByRole("button", { name: "Sign out" }).click();
  await page.goto("/#/lesson/basic-10/learn");
  await expect(page.locator(".unit-head h1, main h1").first()).toBeVisible();
  await expect(page.getByRole("heading", SIGN_IN)).toHaveCount(0);
  await page.goto("/sandbox");
  await expect(page.getByRole("heading", { name: "Sandbox" })).toBeVisible();
  // The Stepper's API answers without a session.
  expect((await page.request.get("/api/tables")).status()).toBe(200);
});

test("the Intermediate syllabus shows a lock on every lesson, Basic none", async ({ page }) => {
  await page.goto("/#/course/intermediate");
  await expect(page.locator(".lesson-row").first()).toBeVisible();
  const rows = await page.locator(".lesson-row").count();
  await expect(page.locator(".lesson-row .state.locked")).toHaveCount(rows);
  await page.goto("/#/course/intermediate/map");
  await expect(page.locator(".map-chip .chip-lock").first()).toBeVisible();
  await page.goto("/#/course/basic");
  await expect(page.locator(".lesson-row").first()).toBeVisible();
  await expect(page.locator(".lock-icon")).toHaveCount(0);
  // Home marks the two courses that ask for it.
  await page.goto("/#/");
  await expect(page.locator(".course-card .card-lock")).toHaveCount(2);
});

test("an Advanced lesson asks to sign in; a wrong password says so", async ({ page }) => {
  await page.goto("/#/lesson/advanced-01/learn");
  await expect(page.getByRole("heading", SIGN_IN)).toBeVisible();
  await expect(
    page.getByText("Sign in to open the Intermediate and Advanced lessons."),
  ).toBeVisible();
  await page.getByLabel("Name").fill("admin");
  await page.getByLabel("Password").fill("nope");
  await page.locator(".sign-in-form").getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("alert")).toHaveText("Wrong name or password");
  await expect(page.getByRole("heading", SIGN_IN)).toBeVisible();
});

test("admin / admin opens the Intermediate lesson; signing out locks it again", async ({
  page,
}) => {
  await page.goto("/#/lesson/sql-intermediate-self-join/learn");
  await expect(page.getByRole("heading", SIGN_IN)).toBeVisible();
  await page.getByLabel("Name").fill("admin");
  await page.getByLabel("Password").fill("admin");
  await page.locator(".sign-in-form").getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("heading", SIGN_IN)).toHaveCount(0);
  await expect(page).toHaveURL(/#\/lesson\/sql-intermediate-self-join/);
  await page.getByRole("button", { name: "Sign out" }).click();
  await expect(page.getByRole("heading", SIGN_IN)).toBeVisible();
  // The model's wording is for signed-in learners only.
  const natural = await page.request.post("/api/meaning/natural", {
    data: { sql: "SELECT 1", language: "en" },
  });
  expect(natural.status()).toBe(401);
});

test("the bar's Sign in offers the screen, and Not now goes back", async ({ page }) => {
  await page.goto("/#/course/basic");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("heading", SIGN_IN)).toBeVisible();
  await page.getByRole("button", { name: "Later" }).click();
  await expect(page.getByRole("heading", SIGN_IN)).toHaveCount(0);
  await page.getByRole("button", { name: "Sign in" }).click();
  await page.getByLabel("Name").fill("admin");
  await page.getByLabel("Password").fill("admin");
  await page.locator(".sign-in-form").getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("button", { name: "Sign out" })).toBeVisible();
  await expect(page.locator(".lesson-row").first()).toBeVisible();
});
