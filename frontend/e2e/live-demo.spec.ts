import { expect, test } from "@playwright/test";
test.use({ storageState: { cookies: [], origins: [] } });
test("Sandbox trên Home tiếp tục chạy khi chọn ví dụ khác sau lỗi", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.route(
    "**/api/steps",
    (route) => route.fulfill({ status: 500, json: { error: "Không chạy được truy vấn" } }),
    { times: 1 },
  );
  await page.goto("/");
  const sandbox = page.getByRole("region", { name: "Sandbox" });
  await expect(sandbox.getByRole("alert")).toContainText("This example did not run");
  await sandbox.locator(".examples-menu summary").click();
  await sandbox.getByRole("button", { name: /^JOIN / }).click();
  await expect(sandbox.getByRole("columnheader", { name: "amount" })).toBeVisible();
  await expect(sandbox.locator('.pipeline [aria-current="step"]')).toContainText("ORDER BY");
});

test("Demo trên Home tự chạy chậm rãi; bấm một bước thì dừng ở bước đó", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await page.goto("/");
  const sandbox = page.getByRole("region", { name: "Sandbox" });
  const count = sandbox.locator(".player-count");
  await expect(count).toHaveText("1 / 3");
  await expect(sandbox.getByRole("button", { name: "Pause" })).toBeVisible();
  // Mỗi bước ở lại đủ lâu để đọc: sau một giây vẫn là bước 1.
  await page.waitForTimeout(1000);
  await expect(count).toHaveText("1 / 3");
  await sandbox.getByRole("button", { name: "Last step" }).click();
  await expect(count).toHaveText("3 / 3");
  await sandbox.locator(".pipeline button").first().click();
  await expect(count).toHaveText("1 / 3");
  await page.waitForTimeout(3000);
  await expect(count).toHaveText("1 / 3");
  await sandbox.getByRole("button", { name: "Play" }).click();
  await expect(count).toHaveText("2 / 3", { timeout: 4000 });
});
