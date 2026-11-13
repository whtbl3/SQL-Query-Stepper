import { expect, test } from "@playwright/test";

/** A lesson in Vietnamese or English (spec 060): the VI | EN switch in the lesson changes
 *  its words, its quiz and the quiz's feedback; the choice is remembered, and the course
 *  page names the lesson and its chapter in it. */
test("the lesson switches between Vietnamese and English, quiz feedback included", async ({
  page,
}) => {
  await page.addInitScript(() => {
    if (!sessionStorage.getItem("lang-seeded")) {
      sessionStorage.setItem("lang-seeded", "1");
      localStorage.setItem("chalkline.content-lang", "vi");
    }
  });
  await page.goto("/#/lesson/basic-01/learn");
  const title = page.locator("#unit-title");
  await expect(title).toHaveText("Database là gì?");
  const english = page.getByRole("group", { name: "Lesson language" }).getByRole("button", {
    name: "EN",
  });
  await english.click();
  await expect(english).toHaveAttribute("aria-pressed", "true");
  await expect(title).toHaveText("What is a database?");
  await expect(
    page.getByRole("heading", { name: "1. From data to a database on a computer" }),
  ).toBeVisible();
  await expect(page.locator(".crumbs")).toContainText("Data & Databases");

  // The quiz and the server's feedback come in English too.
  await page.goto("/#/lesson/basic-01/quiz");
  await expect(page.getByText("In Chalkline Store, what role does PostgreSQL play?")).toBeVisible();
  await page.getByText("It is the collection of sales records itself").click();
  await page.getByRole("button", { name: "Answer", exact: true }).click();
  await expect(page.locator(".quiz-card")).toContainText(
    "A collection of records is not a management system.",
  );

  // Remembered after a reload, and the course page follows it.
  await page.reload();
  await expect(page.getByText("In Chalkline Store, what role does PostgreSQL play?")).toBeVisible();
  await page.goto("/#/course/basic");
  await expect(page.getByText("What is a database?").first()).toBeVisible();

  await page.goto("/#/lesson/basic-01/learn");
  await page
    .getByRole("group", { name: "Lesson language" })
    .getByRole("button", { name: "VI" })
    .click();
  await expect(title).toHaveText("Database là gì?");
});

test("a lesson without English shows no switch", async ({ page }) => {
  await page.goto("/#/lesson/basic-04/learn");
  await expect(page.locator("#unit-title")).toBeVisible();
  await expect(page.getByRole("group", { name: "Lesson language" })).toHaveCount(0);
});
