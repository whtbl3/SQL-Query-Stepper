import assert from "node:assert/strict";
import { expect, test } from "@playwright/test";

test.use({ storageState: { cookies: [], origins: [] } });

const HOME_TITLE = "Học dữ liệu. Hiểu cách nó vận hành.";

test("Trang chủ dùng bố cục Hybrid V8 và bảng màu Chalk", async ({ page }) => {
  // The dark board is the dark theme's; the light theme puts Home on paper.
  await page.goto("/");
  await expect(page.locator(".home-landing-content")).toHaveCSS(
    "background-color",
    "rgb(246, 241, 227)",
  );
  await page.evaluate(() => localStorage.setItem("chalkline.theme", "dark"));
  await page.reload();
  const hero = page.locator(".home-landing-content");
  const heading = hero.getByRole("heading", { name: HOME_TITLE });
  const sandbox = hero.getByRole("region", { name: "Sandbox" });
  await expect(sandbox.getByRole("table")).toBeVisible();
  await expect(sandbox.getByRole("heading", { name: "Sandbox", exact: true })).toHaveCount(0);
  expect(await page.evaluate(() => window.scrollY)).toBe(0);
  await expect(hero).toHaveCSS("background-color", "rgb(14, 34, 41)");
  await expect(hero.getByRole("link", { name: "Khám phá khóa học" })).toHaveCSS(
    "background-color",
    "rgb(169, 211, 229)",
  );
  for (const width of [1920, 1440, 800, 390, 320]) {
    await page.setViewportSize({ width, height: 900 });
    const bounds = await hero.boundingBox();
    const title = await heading.boundingBox();
    const demo = await sandbox.boundingBox();
    assert(bounds && title && demo);
    expect(bounds.x).toBe(0);
    expect(bounds.width).toBe(width);
    if (width > 900) {
      expect(bounds.y + bounds.height).toBeGreaterThanOrEqual(900);
      expect(demo.width).toBeGreaterThan(600);
      expect(demo.x).toBeGreaterThan(title.x + title.width);
      expect(demo.y).toBeLessThan(title.y + title.height);
      await expect(sandbox.getByRole("table")).toBeInViewport();
    } else {
      expect(demo.y).toBeGreaterThan(title.y + title.height);
    }
    expect(demo.x + demo.width).toBeLessThan(width);
    expect(await sandbox.evaluate((el) => el.scrollWidth <= el.clientWidth)).toBe(true);
  }
  await hero.getByRole("link", { name: "Khám phá khóa học" }).click();
  const catalogTitle = page.getByRole("heading", { name: "Khóa học", exact: true });
  await expect(catalogTitle).toBeInViewport();
  const navigation = await page.getByRole("banner").boundingBox();
  const title = await catalogTitle.boundingBox();
  assert(navigation && title);
  expect(title.y).toBeGreaterThan(navigation.y + navigation.height);
});

test("Nền hero là nét phấn tĩnh, không có canvas hay nút hiệu ứng", async ({ page }) => {
  await page.goto("/");
  const hero = page.locator(".home-landing-content");
  await expect(hero.locator(".chalk-plot")).toBeVisible();
  await expect(hero.locator("canvas")).toHaveCount(0);
  await expect(page.getByRole("button", { name: /hiệu ứng/i })).toHaveCount(0);
  await expect(page.getByRole("link", { name: "Chalkline, trang chủ" })).toBeVisible();
});

test("các phần dưới hero hiện dần khi cuộn tới; giảm chuyển động thì không ẩn gì", async ({
  page,
}) => {
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await page.goto("/");
  const card = page.locator(".area-grid > a").first();
  await expect(card).toHaveAttribute("data-reveal-item", "wait");
  await expect(card).toHaveCSS("opacity", "0");
  await card.scrollIntoViewIfNeeded();
  await expect(card).toHaveAttribute("data-reveal-item", "in");
  await expect(card).toHaveCSS("opacity", "1");
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.reload();
  await expect(page.locator("[data-reveal-item]")).toHaveCount(0);
});

test("ba trạng thái Home dùng đăng nhập và tiến độ thật", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await expect(page.getByRole("heading", { name: HOME_TITLE })).toBeVisible();
  await page.mouse.move(0, 0);
  await page.evaluate(() => document.fonts.ready);
  await expect(page.getByRole("region", { name: "Sandbox" }).getByRole("table")).toBeVisible();
  await page.screenshot({ path: "/tmp/home-public.png", fullPage: true });
  await page.getByRole("button", { name: "Đăng nhập", exact: true }).click();
  await page.getByLabel("Tên", { exact: true }).fill("admin");
  await page.getByLabel("Mật khẩu", { exact: true }).fill("admin");
  await page
    .locator(".sign-in-form")
    .getByRole("button", { name: "Đăng nhập", exact: true })
    .click();
  await expect(page.getByRole("heading", { name: "Chọn khóa để bắt đầu" })).toBeVisible();
  await expect(page.locator(".activity-card")).toHaveCount(0);
  await expect(page.locator(".home-intro").first()).toContainText("admin");
  await page.mouse.move(0, 0);
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: "/tmp/home-first-login.png", fullPage: true });
  await page.getByRole("link", { name: "Bắt đầu với Basic", exact: true }).click();
  await expect(page).toHaveURL(/course\/basic$/);
  await page.goto("/#/lesson/basic-01/learn");
  await page.getByRole("link", { name: "Làm quiz", exact: true }).click();
  await page
    .locator(".pill-nav")
    .getByRole("link", { name: "Việc học của tôi", exact: true })
    .click();
  const resume = page.locator(".continue-card");
  await expect(resume.getByRole("link", { name: "Tiếp tục học", exact: true })).toHaveAttribute(
    "href",
    /basic-01\/quiz$/,
  );
  await expect(resume).toContainText("Quiz");
  await expect(page.locator(".activity-card")).toContainText("10 XP");
  await page.mouse.move(0, 0);
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: "/tmp/home-learning.png", fullPage: true });
  await resume.getByRole("link", { name: "Tiếp tục học", exact: true }).click();
  await expect(page).toHaveURL(/basic-01\/quiz$/);
  await page.goto("/#/");
  await page.getByRole("button", { name: "Đăng xuất", exact: true }).click();
  await expect(page.getByRole("heading", { name: HOME_TITLE })).toBeVisible();
  await expect(page.locator(".guest-resume")).toHaveAttribute("href", /basic-01\/quiz$/);
  await page.setViewportSize({ width: 390, height: 844 });
  await expect(page.getByRole("button", { name: "Đăng nhập", exact: true })).toBeInViewport();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
});
