import { expect, test } from "@playwright/test";

// Interviews → Python: classic problems run in the browser (Pyodide) and graded on the
// server's sandbox on hidden tests; a pass shows in the library.

test("the Interviews page switches to the Python library, grouped by topic", async ({ page }) => {
  await page.goto("/#/practice/interviews");
  await page.getByRole("button", { name: "Python", exact: true }).click();
  await expect(page.getByRole("heading", { name: /Python interviews/ })).toBeVisible();
  await expect(page.getByRole("heading", { level: 2, name: "Arrays & hashing" })).toBeVisible();
  await expect(
    page.getByRole("link", { name: "Two numbers that add up to a target" }),
  ).toBeVisible();
  await page.screenshot({ path: "test-results/python-interviews-library.png", fullPage: false });
  // The choice is remembered; SQL comes back with one click.
  await page.reload();
  await expect(page.getByRole("heading", { name: /Python interviews/ })).toBeVisible();
  await page.getByRole("button", { name: "SQL", exact: true }).click();
  await expect(page.getByRole("heading", { name: /SQL interviews/ })).toBeVisible();
});

test("a Python problem runs, fails a hidden test, then passes", async ({ page }) => {
  test.setTimeout(150_000);
  await page.goto("/#/practice/interviews/pyi-two-sum");
  await expect(
    page.getByRole("heading", { level: 1, name: "Two numbers that add up to a target" }),
  ).toBeVisible();
  await expect(page.locator(".python-brief")).toHaveCount(4);
  const editor = page.locator(".python-editor .cm-content");
  const write = async (code: string) => {
    await editor.click();
    await page.keyboard.press("ControlOrMeta+a");
    await page.keyboard.press("Delete");
    await page.keyboard.insertText(code);
  };
  // Right on the example only.
  await write("input()\ninput()\nprint(0, 1)\n");
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.locator(".python-case.is-failed").first()).toContainText("Hidden test 1");
  await write(
    "nums = list(map(int, input().split()))\ntarget = int(input())\nseen = {}\nfor i, x in enumerate(nums):\n    if target - x in seen:\n        print(seen[target - x], i)\n        break\n    seen[x] = i\n",
  );
  await page.getByRole("button", { name: "Run", exact: true }).click();
  const line = page.getByRole("textbox", { name: "Type a line for input()" });
  await line.fill("2 7 11 15", { timeout: 120_000 });
  await line.press("Enter");
  await page.getByRole("textbox", { name: "Type a line for input()" }).fill("9");
  await page.getByRole("textbox", { name: "Type a line for input()" }).press("Enter");
  await expect(page.locator(".python-run")).toContainText("0 1");
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.locator(".python-result-head")).toContainText("Accepted");
  await page.screenshot({ path: "test-results/python-interviews-problem.png", fullPage: false });
  await page.getByRole("button", { name: "Show answer" }).click();
  await expect(page.locator(".python-answer-body")).toContainText("def two_sum");
  await page.goto("/#/practice/interviews");
  await page.getByRole("button", { name: "Python", exact: true }).click();
  await expect(
    page.locator("li[data-passed]").filter({ hasText: "Two numbers that add up to a target" }),
  ).toHaveCount(1);
});
