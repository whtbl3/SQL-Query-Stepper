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
  await expect(page.locator(".dash-tiles")).toHaveCount(0);
  await page.getByRole("button", { name: "Sign in" }).click();
  await page.getByLabel("Name").fill("admin");
  await page.getByLabel("Password").fill("admin");
  await page.locator(".sign-in-form").getByRole("button", { name: "Sign in" }).click();
  // Signed in for the first time: choose a course, without empty activity statistics.
  await expect(page.getByRole("heading", { name: "Pick a course to start" })).toBeVisible();
  await expect(page.locator(".dash-tiles")).toHaveCount(0);
  await page.locator(".avatar-menu summary").click();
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
  // Home marks the courses that ask for it: Intermediate and Advanced, of SQL and Python.
  await page.goto("/#/");
  await expect(page.locator(".course-card .card-lock")).toHaveCount(4);
});

test("an Advanced lesson asks to sign in; a wrong password says so", async ({ page }) => {
  await page.goto("/#/lesson/advanced-02/learn");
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
  await page.locator(".avatar-menu summary").click();
  await page.getByRole("button", { name: "Sign out" }).click();
  await expect(page.getByRole("heading", SIGN_IN)).toBeVisible();
  // Signed out, the server knows no session either.
  expect((await page.request.get("/api/session")).status()).toBe(401);
});

test("the bar's Sign in opens the box over the page, and closing it goes back", async ({
  page,
}) => {
  await page.goto("/#/course/basic");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("heading", SIGN_IN)).toBeVisible();
  await page.getByRole("button", { name: "Close" }).click();
  await expect(page.getByRole("heading", SIGN_IN)).toHaveCount(0);
  // Escape closes it too, and the page stayed underneath all along.
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("dialog", SIGN_IN)).toBeVisible();
  await expect(page.locator(".lesson-row").first()).toBeAttached();
  await page.keyboard.press("Escape");
  await expect(page.getByRole("heading", SIGN_IN)).toHaveCount(0);
  await page.getByRole("button", { name: "Sign in" }).click();
  await page.getByLabel("Name").fill("admin");
  await page.getByLabel("Password").fill("admin");
  await page.locator(".sign-in-form").getByRole("button", { name: "Sign in" }).click();
  // Signed in: the avatar menu stands where Sign in was (spec 065).
  await expect(page.locator(".avatar-menu summary")).toBeVisible();
  await expect(page.locator(".lesson-row").first()).toBeVisible();
});

test("Continue with Google shows only when the server has it set up (spec 059)", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("heading", SIGN_IN)).toBeVisible();
  await expect(page.locator(".sign-in-google")).toHaveCount(0);

  await page.route("/api/auth/providers", (route) =>
    route.fulfill({ json: { password: true, google: true } }),
  );
  await page.goto("/#/course/intermediate");
  await page.reload();
  await page.getByRole("button", { name: "Sign in" }).click();
  const google = page.getByRole("link", { name: "Continue with Google" });
  await expect(google).toBeVisible();
  expect(await google.getAttribute("href")).toBe(
    `/api/auth/google/start?next=${encodeURIComponent("/#/course/intermediate")}`,
  );
  // The shared account's form stays above it.
  await expect(page.getByLabel("Password")).toBeVisible();
});

test("a Google sign-in that did not finish opens the sign-in screen saying so", async ({
  page,
}) => {
  await page.goto("/?signin=failed#/");
  await expect(page.getByRole("heading", SIGN_IN)).toBeVisible();
  await expect(page.locator(".sign-in-notice")).toHaveText(
    "Google sign-in did not finish. Try again.",
  );
  expect(new URL(page.url()).search).toBe("");
});

test("a Google account's progress is merged in and sent back (spec 059)", async ({ page }) => {
  await page.addInitScript(() => {
    if (sessionStorage.getItem("seeded")) return;
    sessionStorage.setItem("seeded", "1");
    localStorage.setItem(
      "sqlstepper.progress",
      JSON.stringify({ v: 2, done: ["basic-01/learn"], skipped: [], last: "basic-01/learn" }),
    );
  });
  await page.route("/api/session", (route) =>
    route.fulfill({ json: { name: "Lan", personal: true } }),
  );
  const sent: Record<string, string>[] = [];
  await page.route("/api/progress", (route) => {
    if (route.request().method() === "PUT") {
      sent.push(route.request().postDataJSON().data);
      return route.fulfill({ json: { saved: true } });
    }
    return route.fulfill({
      json: {
        data: {
          "sqlstepper.progress": JSON.stringify({
            v: 2,
            done: ["basic-02/learn"],
            skipped: [],
            last: null,
          }),
          "chalkline.interviews.passed": JSON.stringify(["second-salary"]),
        },
      },
    });
  });
  await page.goto("/");
  await expect.poll(() => sent.length).toBeGreaterThan(0);
  await expect(page.getByText("Your progress is saved to your Google account.")).toBeVisible();
  const merged = JSON.parse(sent[0]["sqlstepper.progress"]);
  expect(merged.done.sort()).toEqual(["basic-01/learn", "basic-02/learn"]);
  expect(merged.last).toBe("basic-01/learn");
  expect(await page.evaluate(() => localStorage.getItem("chalkline.interviews.passed"))).toBe(
    JSON.stringify(["second-salary"]),
  );
});

test("signed out, progress is neither kept nor shown; signed in, it is", async ({ page }) => {
  await page.goto("/#/lesson/basic-04/quiz");
  await expect(page.locator(".unit-head h1, main h1").first()).toBeVisible();
  // Opening a step signed out remembers nothing.
  expect(await page.evaluate(() => localStorage.getItem("sqlstepper.progress"))).toBeNull();

  // Progress left in this browser from before is not shown to someone signed out.
  await page.evaluate(() =>
    localStorage.setItem(
      "sqlstepper.progress",
      JSON.stringify({
        v: 2,
        done: ["basic-01/learn", "basic-01/quiz", "basic-01/practice"],
        skipped: [],
        last: null,
      }),
    ),
  );
  await page.goto("/#/course/basic");
  await page.reload();
  await expect(page.locator(".lesson-row").first()).toBeVisible();
  await expect(page.locator(".lesson-row .state.done")).toHaveCount(0);

  await page.getByRole("button", { name: "Sign in" }).click();
  await page.getByLabel("Name").fill("admin");
  await page.getByLabel("Password").fill("admin");
  await page.locator(".sign-in-form").getByRole("button", { name: "Sign in" }).click();
  await expect(page.locator(".lesson-row .state.done").first()).toBeVisible();
});
