import { expect, test } from "@playwright/test";

test.use({ storageState: { cookies: [], origins: [] } });

test("Practice là trang của app: mở từ thanh nav, lọc, tìm và mở bài trong hộp thoại", async ({
  page,
}) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await page.locator(".practice-nav summary").click();
  await page
    .getByRole("link", { name: /Thiết kế dữ liệu/ })
    .first()
    .click();
  await expect(page).toHaveURL(/#\/practice\/modeling$/);
  await expect(page).toHaveTitle("Thiết kế dữ liệu, Chalkline");
  await expect(page.locator(".practice-nav")).not.toHaveAttribute("open", "");
  await expect(page.getByRole("link", { name: "Chalkline, trang chủ" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Đăng nhập" })).toBeVisible();
  const cards = page.locator(".practice-card");
  await expect(cards).toHaveCount(15);
  await expect(page.locator(".practice-count")).toHaveText("15 bài tập");
  await page.getByRole("button", { name: /Tất cả độ khó/ }).click();
  await page.getByRole("radio", { name: "Khó" }).click({ force: true });
  await expect(cards).toHaveCount(1);
  await page.locator(".filter-trigger", { hasText: "Khó" }).click();
  await page.getByRole("button", { name: "Đặt lại" }).click();
  await page.keyboard.press("Escape");
  await expect(cards).toHaveCount(15);
  await page.getByPlaceholder("Tìm bài hoặc chủ đề…").fill("star schema");
  await expect(cards.first()).toContainText("E-Commerce Star Schema");
  await cards.first().click();
  const dialog = page.getByRole("dialog");
  await expect(dialog.getByRole("heading", { name: "E-Commerce Star Schema" })).toBeVisible();
  await dialog.getByPlaceholder("Tên bảng mới").fill("1bad");
  await dialog.getByRole("button", { name: "+ Bảng" }).click();
  await expect(dialog.locator(".schema-message")).toContainText("Tên bảng chỉ gồm");
  await dialog.getByPlaceholder("Tên bảng mới").fill("dim_product");
  await dialog.getByRole("button", { name: "+ Bảng" }).click();
  await expect(dialog.locator(".schema-tables caption")).toHaveText([
    "fact_orders",
    "dim_customer",
    "dim_product",
  ]);
  await page.keyboard.press("Escape");
  await expect(dialog).toBeHidden();
});

test("Interviews giữ ghi chú đã lưu; địa chỉ HTML cũ chuyển sang trang mới", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/datacravio/interviews.html");
  await expect(page).toHaveURL(/#\/practice\/interviews$/);
  const cards = page.locator(".practice-card");
  await expect(cards).toHaveCount(8);
  await page.getByRole("button", { name: /Tất cả dạng bài/ }).click();
  await page.getByRole("checkbox", { name: "Coding" }).check({ force: true });
  await expect(cards).toHaveCount(4);
  await page.keyboard.press("Escape");
  await cards.first().click();
  const dialog = page.getByRole("dialog");
  await dialog.getByRole("textbox").fill("Đếm user theo từng bước.");
  await dialog.getByRole("checkbox").first().check();
  await expect(dialog.locator(".interview-progress")).toHaveText("1 / 3 tiêu chí đã đánh dấu");
  await dialog.getByRole("button", { name: "Lưu ghi chú trên trình duyệt" }).click();
  await expect(dialog).toContainText("Đã lưu trong trình duyệt này.");
  await page.reload();
  await cards.first().click();
  await expect(page.getByRole("dialog").getByRole("textbox")).toHaveValue(
    "Đếm user theo từng bước.",
  );
});
