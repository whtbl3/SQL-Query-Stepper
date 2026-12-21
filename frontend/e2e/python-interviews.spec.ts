import { expect, test } from "@playwright/test";

// Interviews → Python: LeetCode-shaped functions, run and graded on the server's sandbox;
// a pass shows in the library.

test("the Interviews page switches to the Python library and filters by topic", async ({
  page,
}) => {
  await page.route("**/api/python-interviews", async (route) => {
    const response = await route.fetch();
    const catalog = await response.json();
    const recent = catalog.problems.find((item: { id: string }) => item.id === "pyi-two-sum");
    recent.published_at = new Date().toISOString();
    await route.fulfill({ response, json: catalog });
  });
  await page.goto("/#/practice/interviews");
  await page.getByRole("button", { name: "Python", exact: true }).click();
  // Titles, skill names and the library's own words follow the content language
  // (2026-12-02); the e2e browser reads Vietnamese.
  await expect(page.getByRole("heading", { name: /Phỏng vấn Python/ })).toBeVisible();
  await expect(page.locator(".iv-rows tr").first().getByText("New", { exact: true })).toBeVisible();
  await page.locator(".shell-page-actions").getByLabel("Thông báo đề mới").click();
  const notifications = page.locator(".iv-notifications-panel");
  const twoSumNotice = notifications.locator('li:has(a[href$="/pyi-two-sum"])');
  await expect(twoSumNotice.getByRole("link")).toHaveAttribute("href", /\/pyi-two-sum$/);
  await twoSumNotice.getByRole("button", { name: "Mảng & hashing" }).click();
  await expect(notifications).toBeHidden();
  await expect(page.getByRole("button", { name: "Mảng & hashing", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "Hai số có tổng bằng mục tiêu" })).toBeVisible();
  await page.screenshot({ path: "test-results/python-interviews-library.png", fullPage: false });
  // The choice is remembered; SQL comes back with one click.
  await page.reload();
  await expect(page.getByRole("heading", { name: /Phỏng vấn Python/ })).toBeVisible();
  await page.getByRole("button", { name: "SQL", exact: true }).click();
  await expect(page.getByRole("heading", { name: /Phỏng vấn SQL/ })).toBeVisible();
});

test("a Python problem is a function: Run on the examples, Submit on every case", async ({
  page,
}) => {
  test.setTimeout(150_000);
  await page.goto("/#/practice/interviews/pyi-two-sum");
  await expect(
    page.getByRole("heading", { level: 1, name: "Hai số có tổng bằng mục tiêu" }),
  ).toBeVisible();
  // LeetCode's shape (2026-11-27): examples as arguments, no input to type.
  await expect(page.locator(".pyf-example")).toHaveCount(3);
  await expect(page.locator(".pyf-example").first()).toContainText("nums = [2, 7, 11, 15]");
  await expect(page.getByText("Custom input")).toHaveCount(0);
  const editor = page.locator(".python-editor .cm-content");
  await expect(editor).toContainText("def two_sum(nums: list[int], target: int) -> list[int]:");
  const write = async (code: string) => {
    await editor.click();
    await page.keyboard.press("ControlOrMeta+a");
    await page.keyboard.press("Delete");
    await page.keyboard.insertText(code);
  };
  // Right on the first example only.
  await write("def two_sum(nums, target):\n    print('debug')\n    return [0, 1]\n");
  await page.getByRole("button", { name: "Run", exact: true }).click();
  await expect(page.locator(".result-count")).toContainText("Wrong Answer", { timeout: 60_000 });
  await expect(page.locator(".iv-verdict")).toContainText("Not quite");
  await expect(page.locator(".iv-verdict")).toContainText("2/3 test cases passed");
  await expect(page.locator(".pyf-case")).toContainText("debug");
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.locator(".result-count")).toContainText("Wrong Answer");
  await expect(page.locator(".iv-verdict")).toContainText("1/7 test cases passed");
  await write(
    "def two_sum(nums, target):\n    seen = {}\n    for i, x in enumerate(nums):\n        if target - x in seen:\n            return [seen[target - x], i]\n        seen[x] = i\n",
  );
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.locator(".iv-verdict")).toContainText("Passed", { timeout: 60_000 });
  await expect(page.locator(".iv-verdict")).toContainText("7/7 test cases passed");
  await page.screenshot({ path: "test-results/python-interviews-problem.png", fullPage: false });
  await page.getByRole("button", { name: "Show answer" }).click();
  await expect(page.locator(".python-answer-body")).toContainText("def two_sum");
  await expect(page.locator(".python-answer-body")).not.toContainText("input()");
  await page.goto("/#/practice/interviews");
  await page.getByRole("button", { name: "Python", exact: true }).click();
  await expect(
    page.locator(".iv-rows tr[data-passed]").filter({ hasText: "Hai số có tổng bằng mục tiêu" }),
  ).toHaveCount(1);
});
