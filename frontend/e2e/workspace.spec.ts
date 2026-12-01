import { expect, test } from "@playwright/test";

test("Advanced opens the chapter review and the guided lab in both languages", async ({ page }) => {
  await page.goto("/#/lesson/advanced-05/quiz");
  await expect(page.getByText(/Đơn 101 có hai dòng hàng/)).toBeVisible();
  await page.goto("/#/lesson/advanced-06/practice");
  await expect(page.getByRole("heading", { name: "Thiết kế dữ liệu cửa hàng" })).toBeVisible();
  await expect(page.getByText(/Kết quả là một đơn với 2 dòng hàng và 3 món/)).toBeVisible();
  await expect(page.locator(".unit-stepper")).toHaveCount(0);

  await page
    .getByRole("group", { name: "Content language" })
    .getByRole("button", { name: "EN" })
    .click();
  await expect(page.getByRole("heading", { name: "Design a store schema" })).toBeVisible();
  await expect(page.getByText(/one order with two item lines and three units/)).toBeVisible();
  await page.getByRole("link", { name: "Finish this lab" }).click();
  await expect(page).toHaveURL(/#\/lesson\/advanced-07/);
  await page.goto("/#/lesson/advanced-06/practice");
  await expect(page.getByText("1/1 steps done, 100%")).toBeVisible();
});

test("VI and EN share the grouping diagram with localized alt text", async ({ page }) => {
  const diagram = "/images/lessons/sql-group-by.svg";
  await page.goto("/#/lesson/basic-41/learn");
  const vietnamese = page.getByRole("img", {
    name: /Đơn 10 và 11 nhập vào nhóm/,
  });
  await expect(vietnamese).toHaveAttribute("src", diagram);
  await vietnamese.scrollIntoViewIfNeeded();
  await expect
    .poll(() => vietnamese.evaluate((image) => (image as HTMLImageElement).naturalWidth))
    .toBeGreaterThan(0);

  await page
    .getByRole("group", { name: "Content language" })
    .getByRole("button", { name: "EN" })
    .click();
  const english = page.getByRole("img", {
    name: /Orders 10 and 11 form customer 1/,
  });
  await expect(english).toHaveAttribute("src", diagram);

  await page.emulateMedia({ reducedMotion: "no-preference" });
  await page.goto(diagram);
  const trace = page.locator(".sql-trace").first();
  const opacity = await trace.evaluate(async (path) => {
    const [animation] = path.getAnimations();
    animation.pause();
    await animation.ready;
    animation.currentTime = 400;
    return getComputedStyle(path).opacity;
  });
  expect(opacity).toBe("1");
  await page.emulateMedia({ reducedMotion: "reduce" });
  await expect(trace).toHaveCSS("opacity", "0");
});

test("the SQL diagram uses the lesson theme even when the system stays light", async ({
  page,
}, testInfo) => {
  await page.emulateMedia({ colorScheme: "light", reducedMotion: "reduce" });
  await page.goto("/#/lesson/basic-41/learn");
  const diagram = page.getByRole("img", { name: /Đơn 10 và 11 nhập vào nhóm/ });
  await diagram.scrollIntoViewIfNeeded();
  await expect
    .poll(() => diagram.evaluate((image) => (image as HTMLImageElement).naturalWidth))
    .toBeGreaterThan(0);

  const tileColor = async (theme: "light" | "dark") => {
    const screenshot = await diagram.screenshot({
      path: testInfo.outputPath(`${theme}.png`),
    });
    return page.evaluate(async (png) => {
      const bytes = Uint8Array.from(atob(png), (character) => character.charCodeAt(0));
      const bitmap = await createImageBitmap(new Blob([bytes], { type: "image/png" }));
      const canvas = new OffscreenCanvas(bitmap.width, bitmap.height);
      const context = canvas.getContext("2d");
      if (!context) throw new Error("Cannot read the rendered diagram");
      context.drawImage(bitmap, 0, 0);
      // The empty left edge of the first order tile, away from its border and number.
      const x = Math.floor((35 / 640) * bitmap.width);
      const y = Math.floor((126 / 296) * bitmap.height);
      return Array.from(context.getImageData(x, y, 1, 1).data);
    }, screenshot.toString("base64"));
  };

  await expect(diagram).toHaveCSS("color-scheme", "light");
  expect(await tileColor("light")).toEqual([252, 249, 240, 255]);
  await page.getByRole("button", { name: "Switch to dark theme" }).click();
  await expect(diagram).toHaveCSS("color-scheme", "dark");
  expect(await tileColor("dark")).toEqual([38, 65, 73, 255]);
});

test("the database architecture follows the lesson language and theme", async ({
  page,
}, testInfo) => {
  await page.emulateMedia({ colorScheme: "light", reducedMotion: "reduce" });
  await page.addInitScript(() => localStorage.setItem("chalkline.theme", "dark"));
  await page.goto("/#/lesson/basic-01/learn");
  const diagram = page.locator("figure.database-architecture");
  await expect(diagram).toHaveAttribute("lang", "vi");
  await expect(diagram.getByText("Kiểm tra ràng buộc")).toBeVisible();

  await page
    .getByRole("group", { name: "Content language" })
    .getByRole("button", { name: "EN" })
    .click();
  await expect(diagram).toHaveAttribute("lang", "en");
  await expect(diagram.getByText("Constraint Checking")).toBeVisible();
  await expect(diagram.getByText("Transaction Management")).toBeVisible();

  for (const [size, width] of [
    ["desktop", 1440],
    ["mobile", 360],
  ] as const) {
    await page.setViewportSize({ width, height: 860 });
    const fills = [];
    for (const theme of ["light", "dark"] as const) {
      await page.getByRole("button", { name: `Switch to ${theme} theme` }).click();
      await expect(page.locator("html")).toHaveAttribute("data-theme", theme);
      await diagram.scrollIntoViewIfNeeded();
      const geometry = await diagram.evaluate((figure) => {
        const box = figure.getBoundingClientRect();
        const layers = [...figure.querySelectorAll(".database-architecture__layer")];
        const tables = [...figure.querySelectorAll(".database-architecture__tables > li")];
        return {
          left: box.left,
          right: box.right,
          ground: getComputedStyle(layers[0]).backgroundColor,
          engine: getComputedStyle(layers[1]).backgroundColor,
          database: getComputedStyle(layers[2]).backgroundColor,
          tableColumns: tables.map((item) => item.getBoundingClientRect().width),
        };
      });
      expect(geometry.left).toBeGreaterThanOrEqual(0);
      expect(geometry.right).toBeLessThanOrEqual(width);
      expect(geometry.ground).toBe(geometry.database);
      expect(geometry.engine).not.toBe(geometry.ground);
      expect(geometry.tableColumns).toHaveLength(3);
      expect(Math.max(...geometry.tableColumns) - Math.min(...geometry.tableColumns)).toBeLessThan(
        1,
      );
      fills.push(geometry.engine);
      await diagram.screenshot({
        path: testInfo.outputPath(`${size}-${theme}.png`),
      });
    }
    expect(fills[0]).not.toBe(fills[1]);
  }
});

test("SQL visual pedagogy · JOIN changes rows and NULL padding", async ({ page }, testInfo) => {
  await page.goto("/#/lesson/sql-intermediate-inner-join/learn");
  const visual = page.locator(".join-explorer");
  await expect(visual).toHaveAttribute("lang", "vi");

  for (const [type, count] of [
    ["INNER JOIN", 3],
    ["LEFT JOIN", 4],
    ["RIGHT JOIN", 4],
    ["FULL OUTER JOIN", 5],
  ] as const) {
    await visual.getByText(type, { exact: true }).click();
    await expect(visual.getByRole("radio", { name: type, exact: true })).toBeChecked();
    await expect(visual.locator("tbody tr")).toHaveCount(count);
    await expect(visual.locator("pre")).toContainText(type);
  }
  await expect(visual.locator("tbody tr").filter({ hasText: "Maya" })).toContainText("NULL");
  await expect(
    visual
      .locator("tbody tr")
      .filter({ hasText: "103" })
      .getByRole("cell", { name: "NULL", exact: true }),
  ).toHaveCount(2);
  await visual.screenshot({ path: testInfo.outputPath("join-vi-desktop-light.png") });

  await page
    .getByRole("group", { name: "Content language" })
    .getByRole("button", { name: "EN" })
    .click();
  await page.getByRole("button", { name: "Switch to dark theme" }).click();
  await page.setViewportSize({ width: 360, height: 900 });
  await expect(visual).toHaveAttribute("lang", "en");
  await expect(visual.getByRole("radio", { name: "FULL OUTER JOIN" })).toBeChecked();
  await expect(visual).toHaveCSS("color-scheme", "dark");
  const box = await visual.boundingBox();
  expect(box && box.x + box.width).toBeLessThanOrEqual(360);
  await visual.screenshot({ path: testInfo.outputPath("join-en-mobile-dark.png") });
});

test("SQL visual pedagogy · frame changes by row, mode and partition", async ({
  page,
}, testInfo) => {
  await page.goto("/#/lesson/sql-intermediate-aggregate-window/learn");
  const visual = page.locator(".window-explorer");
  const sum = visual.locator(".sql-window-total strong");
  await expect(sum).toHaveText("300");
  await visual.getByText("RANGE lũy kế", { exact: true }).click();
  await expect(sum).toHaveText("450");
  await expect(visual.locator('button[data-frame="true"]')).toHaveCount(3);
  await visual.getByText("Frame mặc định", { exact: true }).click();
  await expect(sum).toHaveText("450");
  await visual.getByRole("button", { name: /201/ }).click();
  await expect(sum).toHaveText("100");
  await visual.getByText("Toàn partition", { exact: true }).click();
  await expect(sum).toHaveText("900");
  await visual.screenshot({ path: testInfo.outputPath("window-vi-desktop-light.png") });

  await page
    .getByRole("group", { name: "Content language" })
    .getByRole("button", { name: "EN" })
    .click();
  await page.getByRole("button", { name: "Switch to dark theme" }).click();
  await page.setViewportSize({ width: 360, height: 900 });
  await expect(visual).toHaveAttribute("lang", "en");
  await expect(visual.getByRole("radio", { name: "Entire partition" })).toBeChecked();
  await expect(visual).toHaveCSS("color-scheme", "dark");
  const box = await visual.boundingBox();
  expect(box && box.x + box.width).toBeLessThanOrEqual(360);
  await visual.screenshot({ path: testInfo.outputPath("window-en-mobile-dark.png") });
});
