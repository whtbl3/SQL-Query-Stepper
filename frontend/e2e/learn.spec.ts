import fs from "node:fs";
import path from "node:path";
import { type Page, expect, test } from "@playwright/test";

/** The learning screens of spec 040, numbered as in spec 045, from a fresh browser. The
 *  lessons used here are the browser tests' own (e2e/fixtures), built in by `make e2e`. */
async function fresh(page: Page, hash = "#/") {
  await page.goto("/");
  await page.evaluate(() => localStorage.removeItem("sqlstepper.progress"));
  await page.goto(`/${hash}`);
  await page.reload();
  // The screen is drawn (and a lesson recorded as opened) before the test moves on.
  await page.locator("h1").first().waitFor();
}

/** The Stepper's run button, in either language while the UI moves to Vietnamese. */
test("Home lists the SQL and Python courses and offers Basic on a fresh start", async ({
  page,
}) => {
  await fresh(page);
  // Signed in with nothing started: a course invitation without empty activity statistics.
  await expect(page.getByRole("heading", { name: "Pick a course to start" })).toBeVisible();
  await expect(page.locator(".member-start .home-intro")).toContainText("admin");
  await expect(page.locator(".dash-tiles")).toHaveCount(0);
  await expect(page.locator(".dashboard")).toHaveCount(0);
  const cards = page.locator(".course-card");
  // SQL's three courses, then Python's (spec 061).
  await expect(cards).toHaveCount(6);
  // Each card gives its size as figures; a kind a course does not have is left out.
  await expect(cards.nth(0).locator(".course-facts")).toHaveAttribute("aria-label", "18 lessons");
  await expect(cards.nth(0).locator(".course-facts")).toContainText("Study time");
  await expect(cards.nth(2).locator(".course-facts")).toHaveAttribute("aria-label", "18 lessons");
  // A fresh start is a welcome, not an empty Continue card.
  await expect(page.getByText("Continue", { exact: true })).toHaveCount(0);
  await expect(page.locator(".hero .progress")).toHaveCount(0);
  await page.getByRole("link", { name: "Start with Basic" }).click();
  await expect(page.getByRole("heading", { name: "Basic", level: 1 })).toBeVisible();
});

test("the outline lists Lessons 01-18 in order and nothing else", async ({ page }) => {
  await fresh(page, "#/course/basic");
  // Only the file lessons are on the path: no legacy unit, chapter quiz or practice.
  await expect(page.locator(".section-card")).toHaveCount(4);
  await expect(page.locator(".lesson-row")).toHaveCount(18);
  await expect(page.locator(".quiz-row")).toHaveCount(0);
  await expect(page.locator(".practice-row")).toHaveCount(0);
  // Bài 01-03, then Bài 04-11 in order (replacements keep their legacy IDs); the pilot
  // chapter is superseded and not listed. What is left of the legacy outline follows.
  const core = page.locator(".section-card").nth(1);
  await expect(core.locator(".lesson-no")).toHaveText([
    "04",
    "05",
    "06",
    "07",
    "08",
    "09",
    "10",
    "11",
  ]);
  await expect(core.locator(".lesson-row")).toHaveText([
    /SELECT và FROM/,
    /WHERE/,
    /ORDER BY, LIMIT/,
    /DISTINCT/,
    /IN, BETWEEN/,
    /Các hàm SQL cơ bản/,
    /Hàm tổng hợp/,
    /GROUP BY và HAVING/,
  ]);
  // Bài 12-15, then Bài 16-18: CASE WHEN (new, its stable ID) before the two replacements.
  const expressions = page.locator(".section-card").nth(2);
  await expect(expressions.locator(".lesson-no")).toHaveText(["12", "13", "14", "15"]);
  await expect(expressions.locator(".lesson-row").last()).toContainText("CAST");
  const finish = page.locator(".section-card").nth(3);
  await expect(finish.locator(".lesson-no")).toHaveText(["16", "17", "18"]);
  await expect(finish.locator(".lesson-row")).toHaveText([
    /CASE WHEN/,
    /SELECT hoàn chỉnh/,
    /tổng hợp/,
  ]);
  await expect(page.getByText("sql-pilot")).toHaveCount(0);
  await expect(page.locator(".lesson-row").first()).toContainText("Start here");
  const nullLesson = page.locator(".lesson-row", { hasText: "không đúng" });
  // Nothing done yet: no bar and no "0%", only the state word.
  await expect(nullLesson.locator(".unit-percent")).toHaveCount(0);
});

test("Continue returns to the step opened last", async ({ page }) => {
  await fresh(page, "#/lesson/basic-04/quiz");
  await page.goto("/#/");
  // The personal Home opens the exact last lesson step directly.
  await page.locator(".continue-card").getByRole("link", { name: "Continue learning" }).click();
  await expect(page).toHaveURL(/basic-04\/quiz$/);
});

// Spec 048's "This lesson is being rewritten" note has no unit left to show it: since
// 2026-12-01 every SQL unit on the path is a rewritten file lesson (the note stays in UnitPage).

test("no Vietnamese is left in the interface on Home, a lesson, an exercise or the Stepper (spec 056)", async ({
  page,
}) => {
  // The interface speaks English (spec 056); the course content stays Vietnamese, so only
  // the interface's old words are looked for.
  const OLD = [
    "Chạy câu lệnh",
    "Bước tiếp",
    "Tiếp tục học",
    "Bắt đầu học",
    "Chưa bắt đầu",
    "Đang học",
    "Mục lục",
    "Đăng nhập",
    "Đăng xuất",
    "Hiện tất cả",
    "Ẩn dòng bị loại",
    "Sang quiz",
    "Làm quiz",
    "Bỏ qua quiz",
    "Xem lời giải",
  ];
  const check = async () => {
    const text = await page.locator("body").innerText();
    for (const old of OLD) expect(text, old).not.toContain(old);
  };
  await fresh(page, "#/");
  await check();
  await page.goto("/#/course/basic");
  await check();
  await page.goto("/#/lesson/basic-06/learn");
  await check();
  // (The Stepper beside a legacy exercise is no longer on the Basic path.)
});

test("old addresses and progress follow the new numbering", async ({ page }) => {
  await page.goto("/");
  await page.evaluate(() =>
    localStorage.setItem(
      "sqlstepper.progress",
      JSON.stringify({ done: ["basic-05/learn"], skipped: [], last: "basic-05/learn" }),
    ),
  );
  // The app reads its progress when it loads, so it loads again with the old one stored.
  await page.goto("/#/review/basic-r2");
  await page.reload();
  await expect(page.locator(".course-card")).toHaveCount(6);
  await page.goto("/#/course/basic");
  await expect(page.locator(".lesson-row", { hasText: "WHERE — Lọc dữ liệu" })).toContainText(
    "In progress",
  );
  const stored = await page.evaluate(() => localStorage.getItem("sqlstepper.progress"));
  expect(JSON.parse(stored ?? "{}")).toMatchObject({ v: 2, done: ["basic-06/learn"] });
});

test("the knowledge map puts lessons on their clause and marks the next one", async ({ page }) => {
  await fresh(page, "#/lesson/basic-06");
  await page.goto("/#/course/basic/map");
  const where = page.locator(".station", {
    has: page.locator(".station-name", { hasText: "WHERE" }),
  });
  await expect(where.locator(".map-chip.is-current")).toContainText("Continue here");
  // The next lesson stands out; the chapter's quiz and practices are not on the map.
  await expect(page.locator(".map-chip.is-next")).toContainText("ORDER BY");
});

test("screens keep switching when scrollTo returns a Promise, as in newer Chrome", async ({
  page,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.addInitScript(() => {
    const scroll = window.scrollTo.bind(window);
    window.scrollTo = ((...args: Parameters<typeof window.scrollTo>) => {
      scroll(...args);
      return Promise.resolve();
    }) as typeof window.scrollTo;
  });
  await fresh(page, "#/lesson/basic-04/learn");
  await page.getByRole("link", { name: /^Done reading/ }).click();
  // A file lesson's quiz hides the step bar: Learn → Quiz, then up to the course.
  await page.locator(".crumbs a").click();
  await expect(page.getByRole("heading", { name: "Basic", level: 1 })).toBeVisible();
  await page.getByRole("link", { name: "My learning", exact: true }).click();
  await expect(page.locator(".course-card")).toHaveCount(6);
  await page.goBack();
  await expect(page.getByRole("heading", { name: "Basic", level: 1 })).toBeVisible();
  expect(errors).toEqual([]);
});

test("the sandbox links back to the courses", async ({ page }) => {
  await page.goto("/sandbox");
  await expect(page.getByRole("heading", { name: "Sandbox" })).toBeVisible();
  // The Sandbox is a workspace: no sidebar, the navigation is in the menu (2026-12-03).
  await expect(page.locator(".app-shell > .side-nav")).toHaveCount(0);
  await page.getByRole("button", { name: "Menu" }).click();
  await page.getByRole("link", { name: "Courses" }).click();
  await expect(page.locator(".course-card")).toHaveCount(6);
});

test("the bar holds no Continue: continuing is on Home and the course page", async ({ page }) => {
  await fresh(page, "#/lesson/intermediate-05/learn");
  await page.goto("/#/course/basic");
  await expect(page.locator(".side-nav")).not.toContainText("Continue here");
});

test("no cursor glow: a course card, a page and the focus ring", async ({ page }) => {
  await fresh(page);
  // Nothing follows the mouse: no page lens, and a card's background does not change
  // under it.
  await expect(page.locator(".page-spot")).toHaveCount(0);
  const card = page.locator(".course-card").first();
  const before = await card.boundingBox();
  if (!before) throw new Error("no card");
  await page.mouse.move(before.x + 40, before.y + 30);
  await page.mouse.move(before.x + 220, before.y + 90, { steps: 5 });
  expect(await card.evaluate((el) => getComputedStyle(el).backgroundImage)).not.toContain("radial");
  expect(await card.boundingBox()).toEqual(before);

  // Keyboard focus still shows a ring around the card.
  await card.locator("h3 a").focus();
  await page.keyboard.press("Shift+Tab");
  await page.keyboard.press("Tab");
  expect(await card.evaluate((el) => getComputedStyle(el).outlineStyle)).toBe("solid");
});

test("Home turns from the welcome into a course card, and counts only finished steps", async ({
  page,
}) => {
  await fresh(page, "#/lesson/basic-04/learn");
  // Opening a lesson makes its course the one to continue, but completes nothing.
  await page.goto("/#/");
  await expect(page.getByRole("heading", { name: "Pick a course to start" })).toHaveCount(0);
  const card = page.locator(".continue-card");
  await expect(page.getByRole("heading", { name: "Continue learning", level: 1 })).toBeVisible();
  await expect(card).toContainText("SQL Basic");
  await expect(card).not.toContainText("do not run");
  await expect(card.locator(".continue-progress")).toContainText("0%");
  await expect(card.getByRole("link", { name: "Continue learning" })).toHaveAttribute(
    "href",
    /basic-04\/learn$/,
  );

  // Finishing Learn (one of the lesson's three steps) moves the course on a little.
  await page.goto("/#/lesson/basic-04/learn");
  await page.getByRole("link", { name: /^Done reading/ }).click();
  await page.goto("/#/");
  // One step of Basic's 54 (18 lessons × 3).
  await expect(card.locator(".continue-progress")).toContainText("2%");
});

test("My activity shows the learner, a streak and XP earned only by finished steps", async ({
  page,
}) => {
  await page.goto("/");
  await page.evaluate(() => localStorage.removeItem("sqlstepper.days"));
  await fresh(page, "#/lesson/basic-04/learn");
  await page.goto("/#/");
  // The dashboard's figures (spec 065): the streak and XP tiles beside the course card.
  const streak = page.locator(".dash-tiles .tile-streak .tile-value");
  const xp = page.locator(".dash-tiles .tile-xp .tile-value");
  await expect(page.locator(".member-heading .home-intro")).toContainText("admin");
  // Opening a lesson earns nothing.
  await expect(streak).toHaveText(/^0\s*days$/);
  await expect(xp).toHaveText(/^0\s*XP$/);
  // Finishing Learn: a day in the streak and 10 XP, and a lit day on the year's grid.
  await page.goto("/#/lesson/basic-04/learn");
  await page.getByRole("link", { name: /^Done reading/ }).click();
  await page.goto("/#/");
  await expect(streak).toHaveText(/^1\s*day$/);
  await expect(xp).toHaveText(/^10\s*XP$/);
  // The profile page (spec 065): the same figures, a lit day on the year's grid, the skills.
  await page.locator(".avatar-menu summary").click();
  await page.locator(".avatar-panel").getByRole("link", { name: "Profile" }).click();
  await expect(page).toHaveURL(/#\/profile$/);
  await expect(page.locator(".heat-grid .heat-cell[data-today]")).toHaveAttribute("data-heat", "1");
  await expect(page.locator(".skill-radar")).toBeVisible();
  await expect(page.locator(".skill-list li")).toHaveCount(6);
});

/** Every figure the lessons hold (spec 044), read from the lesson files. */
function lessonFigures(): { unit: string; index: number; figure: string; caption?: string }[] {
  const dir = path.resolve("src/learn/lessons");
  // In the browser tests' build a test lesson of the same id replaces the real one.
  const replaced = new Set(fs.readdirSync(path.resolve("e2e/fixtures/lessons")));
  // Units a published file lesson replaces (Bài 01-11) no longer draw their legacy figures.
  for (const id of ["01", "02", "03", "04", "06", "09", "16", "20", "25", "32", "41"])
    replaced.add(`basic-${id}.json`);
  return fs.readdirSync(dir).flatMap((file) => {
    if (replaced.has(file)) return [];
    // A unit being rewritten on the English data shows no content yet (spec 048).
    if (JSON.parse(fs.readFileSync(path.join(dir, file), "utf8")).legacy) return [];
    const unit = JSON.parse(fs.readFileSync(path.join(dir, file), "utf8"));
    const blocks: Record<string, string>[] = unit.learn?.blocks ?? [];
    return blocks.flatMap((b, index) =>
      "figure" in b ? [{ unit: unit.unit, index, figure: b.figure, caption: b.caption }] : [],
    );
  });
}

test("every lesson figure sits in its place, named and captioned, drawn for the column", async ({
  page,
}) => {
  const figures = lessonFigures();
  test.skip(figures.length === 0, "No lesson has a figure yet.");
  for (const f of figures) {
    await fresh(page, `#/lesson/${f.unit}/learn`);
    // Its place among the blocks: the n-th block of the Learn step (after the tools row).
    const block = page.locator(".learn-body > :not(.learn-tools, .step-end)").nth(f.index);
    await expect(block).toHaveClass(/lesson-figure/);
    const drawn = block.locator(".figure-drawing");
    await expect(drawn).toHaveAttribute("role", "img");
    await expect(drawn).toHaveAttribute("aria-label", /\S/);
    if (f.caption) await expect(block.locator("figcaption")).toHaveText(f.caption);
    const fig = await block.boundingBox();
    const column = await page.locator(".learn-body").boundingBox();
    const drawing = await block.locator("svg").boundingBox();
    if (!fig || !column || !drawing) throw new Error(`no figure ${f.figure}`);
    expect(fig.x + fig.width).toBeLessThanOrEqual(column.x + column.width + 1);
    // Drawn for the column, not shrunk into it: its text stays at the size it was drawn.
    const viewWidth = await block
      .locator("svg")
      .evaluate((el) => (el as SVGSVGElement).viewBox.baseVal.width);
    expect(drawing.width / viewWidth, f.figure).toBeGreaterThan(0.9);
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(
      await page.evaluate(() => window.innerWidth),
    );
  }
});
