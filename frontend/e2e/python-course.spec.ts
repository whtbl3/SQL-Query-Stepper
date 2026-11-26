import { expect, test } from "@playwright/test";

// The Python course (spec 061): on Home's shelf, its contents, a lesson in both languages,
// its quiz, and its practice: Run in the browser (Pyodide, loaded from its CDN), Submit
// graded on the server on the example and hidden tests.

test("Home shelves the three Python courses", async ({ page }) => {
  await page.goto("/#/");
  await page.getByRole("button", { name: "Python", exact: true }).click();
  for (const level of ["Basic", "Intermediate", "Advanced"])
    await expect(page.getByRole("link", { name: `Python ${level}`, exact: true })).toBeVisible();
});

test("the contents introduce each chapter and list its lessons in order", async ({ page }) => {
  await page.goto("/#/course/python-basic");
  await expect(page.getByRole("heading", { level: 1, name: "Python Basic" })).toBeVisible();
  await expect(page.locator(".course-intro")).toContainText("No programming experience needed.");
  const first = page.locator(".section-card").first();
  await expect(first.getByRole("heading", { level: 2 })).toContainText("Chapter 1");
  await expect(first.locator(".section-intro")).toHaveText(
    "Nhận diện object, type và built-in functions trước khi đặt tên cho value.",
  );
  await expect(first.locator(".lesson-row").first()).toContainText("Python và các core data types");
  await expect(first.locator(".lesson-row").nth(1)).toContainText(
    "Nhận diện type qua cách viết value",
  );
  await expect(first.locator(".lesson-row").nth(2)).toContainText("Names, values và objects");
  await expect(page.locator(".section-card")).toHaveCount(6);
  await expect(page.getByRole("link", { name: "Knowledge map" })).toHaveCount(0);
  await page.goto("/#/course/python-advanced");
  await expect(page.locator(".course-intro")).toContainText("Dự án báo cáo bán hàng từ CSV");
});

test("a lesson reads in Vietnamese and English, then its quiz is graded", async ({ page }) => {
  await page.goto("/#/lesson/python-basic-variables/learn");
  await expect(
    page.getByRole("heading", { name: "Hai name có thể cùng tham chiếu một object" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "EN", exact: true }).click();
  await expect(
    page.getByRole("heading", { name: "Two names can refer to one object" }),
  ).toBeVisible();
  await expect(page.locator(".lesson-python").first()).toContainText("score = 12");
  await page.goto("/#/lesson/python-basic-variables/quiz");
  await page.getByText("10", { exact: true }).click();
  await page.getByRole("button", { name: "Answer" }).click();
  await expect(page.getByText("still refers to 10")).toBeVisible();
});

test("a program runs in the browser and is graded on hidden tests", async ({ page }) => {
  test.setTimeout(150_000);
  await page.goto("/#/lesson/python-basic-variables/learn");
  await page.getByRole("link", { name: /^Done reading/ }).click();
  // The practice opens straight away: the quiz need not be done first.
  await page.goto("/#/lesson/python-basic-variables/practice");
  const editor = page.locator(".python-editor .cm-content");
  const write = async (code: string) => {
    await editor.click();
    await page.keyboard.press("ControlOrMeta+a");
    await page.keyboard.press("Delete");
    await page.keyboard.insertText(code);
  };
  // Right on the example only: the hidden test says so, without its input.
  await write("input()\ninput()\nprint(10)\nprint(15)\n");
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.locator(".exercise-verdict")).toContainText("Ca kiểm tra ẩn 1");
  await expect(page.locator(".python-case.is-failed")).toContainText("Hidden test 1");
  await write("score = int(input())\nbonus = int(input())\nprint(score)\nprint(score + bonus)\n");
  // Run gives the example's input, nothing to type, and sets the output over the expected
  // one (2026-11-15).
  await page.getByRole("button", { name: "Run", exact: true }).click();
  await expect(page.locator(".py-example-run")).toContainText("Matches the expected output", {
    timeout: 120_000,
  });
  // Custom input is a terminal: the program stops at each input() and the learner types.
  await page.getByRole("button", { name: "Custom input" }).click();
  await page.getByRole("button", { name: "Run", exact: true }).click();
  const line = page.getByRole("textbox", { name: "Type a line for input()" });
  await line.fill("10", { timeout: 120_000 });
  await line.press("Enter");
  await page.getByRole("textbox", { name: "Type a line for input()" }).fill("5");
  await page.getByRole("textbox", { name: "Type a line for input()" }).press("Enter");
  await expect(page.locator(".python-run")).toContainText("10\n5\n10\n15");
  await expect(page.locator(".python-run")).toContainText("Program finished");
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.locator(".exercise-verdict")).toContainText("Passed");
  // A pass names the tests, not the explanation: that is in the answer (2026-11-15).
  await expect(page.locator(".exercise-verdict")).toContainText(/All \d+ tests passed/);
  await page.goto("/#/course/python-basic");
  // Reading and the program are done; the quiz is still to do, so the lesson is 2 of 3.
  await expect(page.locator(".lesson-row").nth(2)).toContainText("2/3");
});

test("a Python practice reveals its worked answer only when requested", async ({ page }) => {
  await page.goto("/#/lesson/python-basic-numbers/practice");
  await expect(page.getByRole("button", { name: "Show answer" })).toBeVisible();
  await expect(page.locator(".python-answer-body")).toBeHidden();

  await page.getByRole("button", { name: "Show answer" }).click();
  await expect(page.locator(".python-answer-body")).toContainText("tickets // capacity");
  await expect(page.locator(".python-answer-body")).toContainText("tickets % capacity");
  const explanation = page.locator(".python-answer-explanation");
  await expect(explanation).toHaveText(/.{20,}/);
  const vietnamese = await explanation.innerText();

  await page.getByRole("button", { name: "EN", exact: true }).click();
  await expect(explanation).not.toHaveText(vietnamese);

  await page.getByRole("button", { name: "Hide answer" }).click();
  await expect(page.locator(".python-answer-body")).toBeHidden();
});

test("the orientation is reading only and completes when read", async ({ page }) => {
  await page.goto("/#/lesson/python-basic-orientation/learn");
  await expect(page.getByRole("heading", { name: "Object và type" })).toBeVisible();
  await page.getByRole("button", { name: "EN", exact: true }).click();
  await expect(page.locator(".lesson-body, main").first()).toContainText("Guido van Rossum");
  await page.getByRole("link", { name: /^Done reading/ }).click();
  await page.goto("/#/course/python-basic");
  await expect(page.locator(".lesson-row").first()).toContainText("Xong");
});

test("The Python console sits on the editor's surface in both themes", async ({ page }) => {
  // Regression (2026-11-13): in the light theme the console kept a hard-coded dark fill.
  for (const theme of ["light", "dark"]) {
    await page.goto("/");
    await page.evaluate((t) => localStorage.setItem("chalkline.theme", t), theme);
    await page.goto("/#/lesson/python-basic-variables/practice");
    await page.reload();
    const panel = page.locator(".python-panel");
    await expect(panel).toBeVisible();
    const editorBg = await page
      .locator(".cm-editor")
      .first()
      .evaluate((e) => getComputedStyle(e).backgroundColor);
    await expect(panel).toHaveCSS("background-color", editorBg);
  }
});
