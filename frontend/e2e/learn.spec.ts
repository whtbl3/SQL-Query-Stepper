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

async function typeQuery(page: Page, sql: string) {
  await page.locator(".cm-content").click();
  await page.keyboard.press("ControlOrMeta+a");
  await page.keyboard.type(sql);
}

const step = (page: Page, name: string) => page.locator(".step-item", { hasText: name });

test("Home lists the three courses and offers Basic on a fresh start", async ({ page }) => {
  await fresh(page);
  // Signed in with nothing started: an invitation beside My Activity.
  await expect(page.getByRole("heading", { name: "Start learning today" })).toBeVisible();
  await expect(page.locator(".activity-card .who-name")).toHaveText("admin");
  const cards = page.locator(".course-card");
  await expect(cards).toHaveCount(3);
  await expect(cards.nth(0)).toContainText("29 lessons, 5 chapter quizzes and 16 practices");
  await expect(cards.nth(2)).toContainText("31 lessons, 8 chapter quizzes and 11 practices");
  // A fresh start is a welcome, not an empty Continue card.
  await expect(page.getByText("Continue learning")).toHaveCount(0);
  await expect(page.locator(".hero .progress")).toHaveCount(0);
  await page.getByRole("link", { name: "Get started" }).click();
  await expect(page.getByRole("heading", { name: "Basic", level: 1 })).toBeVisible();
});

test("the outline lists each chapter's fifty units in order, quizzes and practices marked", async ({
  page,
}) => {
  await fresh(page, "#/course/basic");
  await expect(page.locator(".section-card")).toHaveCount(6);
  await expect(page.locator(".lesson-row")).toHaveCount(50);
  await expect(page.locator(".quiz-row")).toHaveCount(5);
  await expect(page.locator(".practice-row")).toHaveCount(16);
  const where = page.locator(".section-card").nth(1);
  await expect(where.locator(".lesson-no")).toHaveText([
    "04",
    "05",
    "06",
    "07",
    "08",
    "09",
    "10",
    "11",
    "12",
    "13",
    "14",
    "15",
  ]);
  await expect(where.locator(".quiz-row")).toContainText("Quiz: SELECT & WHERE");
  await expect(where.locator(".quiz-row .unit-kind")).toHaveText("Chapter quiz");
  await expect(page.locator(".lesson-row").first()).toContainText("Start here");
  const nullLesson = page.locator(".lesson-row", { hasText: "không đúng" });
  await expect(nullLesson.locator(".unit-percent")).toHaveText("0%");
});

test("a lesson's three steps switch in the page and keep the Stepper's query", async ({ page }) => {
  await fresh(page, "#/lesson/basic-10");
  await expect(page).toHaveURL(/#\/lesson\/basic-10$/);
  await expect(step(page, "Learn")).toHaveClass(/is-current/);
  // Learn opens with the text alone; Show Stepper runs the first example (spec 044).
  await expect(page.locator(".unit-stepper")).toBeHidden();
  await page.getByRole("button", { name: "Show Stepper" }).click();
  await expect(page.locator(".unit-stepper .result")).toBeVisible();
  await page.evaluate(() => {
    (window as unknown as { stayed: boolean }).stayed = true;
  });
  await page.getByRole("button", { name: "Run in Stepper" }).nth(1).click();
  await expect(page.locator(".unit-stepper .pipeline")).toContainText("'Hà Nội'");

  await page.getByRole("link", { name: "Start the quiz" }).click();
  await expect(page).toHaveURL(/basic-10\/quiz$/);
  await expect(step(page, "Learn")).toContainText("Done");
  await expect(page.locator(".unit-stepper")).toBeHidden();

  await step(page, "Practice").click();
  await expect(page.locator(".unit-stepper")).toBeVisible();
  await expect(page.locator(".unit-stepper .pipeline")).toBeVisible();
  expect(await page.evaluate(() => (window as unknown as { stayed?: boolean }).stayed)).toBe(true);
});

test("the quiz has hints, explains a wrong answer, and can be skipped", async ({ page }) => {
  await fresh(page, "#/lesson/basic-10/quiz");
  await expect(page.locator(".quiz-card")).toContainText("Question 1 of 2");
  await page.getByRole("button", { name: "See hint" }).click();
  await expect(page.locator(".hint-line")).toContainText("Hint:");
  await page.getByText("Every customer but An, including those with no email").click();
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.locator(".result-note")).toContainText("Not quite");
  await expect(page.locator(".options label.is-right")).toContainText("email is known");
  await page.getByRole("button", { name: "Next question" }).click();
  await page.getByText("WHERE email IS NULL").click();
  await page.getByRole("button", { name: "Submit" }).click();
  await page.getByRole("button", { name: "See the result" }).click();
  await expect(page.locator(".quiz-card")).toContainText("1 of 2 right");
  await expect(step(page, "Quiz")).toContainText("Done");

  await fresh(page, "#/lesson/basic-10/quiz");
  await page.getByRole("button", { name: "Skip quiz" }).click();
  await expect(page).toHaveURL(/basic-10\/practice$/);
  await expect(step(page, "Quiz")).toContainText("Skipped");
});

test("practice: a wrong answer says what differs; solving it finishes the lesson", async ({
  page,
}) => {
  await fresh(page, "#/lesson/basic-10/practice");
  await page.getByRole("button", { name: "Check my query" }).click();
  const note = page.locator(".result-note");
  await expect(note).toContainText("Other rows");
  await expect(note).toContainText("3 rows of the answer are missing from yours.");
  await expect(page.locator(".unit-stepper .result")).toBeVisible();

  await typeQuery(
    page,
    "SELECT full_name FROM customers WHERE email <> 'an.nguyen@mail.vn' OR email IS NULL",
  );
  await page.getByRole("button", { name: "Check my query" }).click();
  await expect(note).toContainText("Correct");
  await expect(step(page, "Practice")).toContainText("Done");
  await expect(page.locator(".unit-course")).toContainText("1 of 3 steps done, 33%");

  await page.goto("/#/lesson/basic-10/learn");
  await page.getByRole("link", { name: "Start the quiz" }).click();
  await page.getByRole("button", { name: "Skip quiz" }).click();
  await page.goto("/#/course/basic");
  await expect(page.locator(".lesson-row", { hasText: "không đúng" })).toContainText(
    "Done, quiz skipped",
  );
  await expect(page.locator(".course-progress")).toContainText("1 of 50 done");
  await expect(
    page.locator(".lesson-row", { hasText: "không đúng" }).locator(".unit-percent"),
  ).toHaveText("100%");
});

test("a query error is the Stepper's own and counts for nothing", async ({ page }) => {
  await fresh(page, "#/lesson/basic-10/practice");
  await typeQuery(page, "DELETE FROM customers");
  await page.getByRole("button", { name: "Check my query" }).click();
  await expect(page.getByRole("alert").filter({ hasText: "Your query did not run" })).toContainText(
    "Only SELECT",
  );
  await expect(step(page, "Practice")).not.toContainText("Done");
});

test("Continue returns to the step opened last", async ({ page }) => {
  await fresh(page, "#/lesson/basic-10/quiz");
  await page.goto("/#/");
  // Home's card opens the course; the course page's Continue opens the step.
  await page.getByRole("link", { name: "Continue learning" }).click();
  await expect(page).toHaveURL(/#\/course\/basic$/);
  await page.locator(".course-progress").getByRole("link", { name: "Continue" }).click();
  await expect(page).toHaveURL(/basic-10\/quiz$/);
});

test("a chapter quiz has its quiz only, with where each question comes from", async ({ page }) => {
  // Every unit of the three courses is written (spec 047): none says "No content yet".
  await fresh(page, "#/lesson/basic-21");
  await expect(
    page.getByRole("heading", { name: "Quiz: Sắp xếp & giới hạn", level: 1 }),
  ).toBeVisible();
  await expect(page.locator(".unit-head")).toContainText("Chapter quiz, 21 of 50");
  await expect(page.locator(".question-from")).toContainText("B16");
  await expect(step(page, "Quiz")).toBeVisible();
  await expect(step(page, "Learn")).toHaveCount(0);
});

test("a chapter quiz and a chapter practice are units of their own (spec 045)", async ({
  page,
}) => {
  await fresh(page, "#/lesson/basic-11");
  await expect(page.locator(".quiz-card")).toContainText("Question 1 of 3");
  await page.getByRole("button", { name: "Skip quiz" }).click();
  await expect(page).toHaveURL(/basic-12/);
  await expect(
    page.getByRole("heading", { name: "Thực hành: Truy vấn đầu tiên", level: 1 }),
  ).toBeVisible();
  await typeQuery(page, "SELECT full_name, city FROM customers");
  await page.getByRole("button", { name: "Check my query" }).click();
  await expect(page.locator(".result-note")).toContainText("Correct");
  // Not done yet: its questions about the result come first.
  await expect(step(page, "Practice")).not.toContainText("Done");
  const asked = page.locator(".result-questions");
  await asked.getByLabel("Your answer").fill("15");
  await asked.getByText("Hà Nội").click();
  await asked.getByRole("button", { name: "Check my answers" }).click();
  await expect(step(page, "Practice")).toContainText("Done");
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
  await expect(page.locator(".course-card")).toHaveCount(3);
  await page.goto("/#/course/basic");
  await expect(page.locator(".lesson-row", { hasText: "WHERE lọc dữ liệu" })).toContainText(
    "In progress",
  );
  const stored = await page.evaluate(() => localStorage.getItem("sqlstepper.progress"));
  expect(JSON.parse(stored ?? "{}")).toMatchObject({ v: 2, done: ["basic-06/learn"] });
});

test("an Advanced practice beyond SELECT is worked examples, read and marked as read", async ({
  page,
}) => {
  await fresh(page, "#/lesson/advanced-07/practice");
  await expect(page.locator(".unit-stepper")).toHaveCount(0);
  await expect(page.locator(".exercise-explain.worked")).toContainText("INSERT");
  await expect(page.getByRole("button", { name: "Check my query" })).toHaveCount(0);
  const tabs = page.locator(".exercise-tabs button");
  const count = Math.max(await tabs.count(), 1);
  // Each read exercise leads on to the next one, until the last.
  for (let i = 0; i < count; i++) {
    await page.getByRole("button", { name: "Mark as read" }).click();
    if (i + 1 < count) {
      await page.getByRole("button", { name: "Next exercise" }).click();
      await expect(tabs.nth(i + 1)).toHaveAttribute("aria-current", "true");
    } else {
      await expect(page.getByRole("button", { name: "Next exercise" })).toHaveCount(0);
    }
  }
  await expect(step(page, "Practice")).toContainText("Done");
});

test("the knowledge map puts lessons on their clause and marks the next one", async ({ page }) => {
  await fresh(page, "#/lesson/basic-10");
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
  await fresh(page, "#/lesson/basic-10/learn");
  await page.getByRole("link", { name: "Start the quiz" }).click();
  await step(page, "Practice").click();
  await page.locator(".crumbs a").click();
  await expect(page.getByRole("heading", { name: "Basic", level: 1 })).toBeVisible();
  await page.getByRole("link", { name: "Courses", exact: true }).click();
  await expect(page.locator(".course-card")).toHaveCount(3);
  await page.goBack();
  await expect(page.getByRole("heading", { name: "Basic", level: 1 })).toBeVisible();
  expect(errors).toEqual([]);
});

test("the sandbox links back to the courses", async ({ page }) => {
  await page.goto("/sandbox");
  await expect(page.getByRole("heading", { name: "SQL Query Stepper" })).toBeVisible();
  await page.getByRole("link", { name: "Courses" }).click();
  await expect(page.locator(".course-card")).toHaveCount(3);
});

test("the bar holds no Continue: continuing is on Home and the course page", async ({ page }) => {
  await fresh(page, "#/lesson/intermediate-05/learn");
  await page.goto("/#/course/basic");
  await expect(page.locator(".learn-bar")).not.toContainText("Continue");
  // The wordmark, two links and Sign out; a lesson title in the bar would add 200 px or more.
  const bar = await page.locator(".pill-nav").boundingBox();
  expect(bar?.width ?? Number.POSITIVE_INFINITY).toBeLessThan(480);
});

test("a page-wide glow follows the mouse anywhere and fades when it leaves", async ({ page }) => {
  await fresh(page);
  const layer = page.locator(".page-spot");
  const at = () =>
    page.evaluate(() => [
      document.documentElement.style.getPropertyValue("--px"),
      document.documentElement.style.getPropertyValue("--py"),
    ]);
  // The listener is installed with the page; move only once it is there.
  await expect(layer).toBeAttached();
  // Empty ground first, then over a card: the layer's spot is wherever the mouse is.
  await page.mouse.move(1300, 120);
  await expect.poll(at).toEqual(["1300px", "120px"]);
  await expect(layer).toHaveClass(/is-on/);
  await page.mouse.move(400, 760, { steps: 6 });
  await expect.poll(at).toEqual(["400px", "760px"]);
  await page.mouse.move(900, 300, { steps: 6 });
  await expect.poll(at).toEqual(["900px", "300px"]);
  // Leaving the window (an out with nowhere to go) fades it out.
  await page.evaluate(() =>
    document.body.dispatchEvent(
      new PointerEvent("pointerout", { bubbles: true, pointerType: "mouse", relatedTarget: null }),
    ),
  );
  await expect(layer).not.toHaveClass(/is-on/);
});

test("a course card's glow follows the mouse inside it and changes nothing else", async ({
  page,
}) => {
  await fresh(page);
  const card = page.locator(".course-card").first();
  const before = await card.boundingBox();
  if (!before) throw new Error("no card");
  const local = () =>
    card.evaluate((el) => [el.style.getPropertyValue("--mx"), el.style.getPropertyValue("--my")]);
  await page.mouse.move(before.x + 40, before.y + 30);
  await expect.poll(local).toEqual(["40px", "30px"]);
  await page.mouse.move(before.x + 220, before.y + 90, { steps: 5 });
  await expect.poll(local).toEqual(["220px", "90px"]);
  expect(await card.evaluate((el) => getComputedStyle(el).backgroundImage)).toContain("radial");
  expect(await card.boundingBox()).toEqual(before);

  // Keyboard focus shows a ring around the card.
  await card.locator("h3 a").focus();
  await page.keyboard.press("Shift+Tab");
  await page.keyboard.press("Tab");
  expect(await card.evaluate((el) => getComputedStyle(el).outlineStyle)).toBe("solid");
});

test("Home's glow switch turns the glow off and on, and leaves the Stepper's motion", async ({
  page,
}) => {
  await fresh(page);
  const glow = page.getByRole("button", { name: "Glow" });
  await expect(glow).toHaveAttribute("aria-pressed", "true");
  await glow.click();
  await expect(glow).toHaveAttribute("aria-pressed", "false");
  await expect(page.locator(".page-spot")).toBeHidden();
  const card = page.locator(".course-card").first();
  const b = await card.boundingBox();
  if (!b) throw new Error("no card");
  await page.mouse.move(b.x + 100, b.y + 50, { steps: 4 });
  await page.waitForTimeout(100);
  expect(await card.evaluate((el) => el.style.getPropertyValue("--mx"))).toBe("");
  // The Stepper keeps its own motion switch, still on; a lesson has no glow switch.
  await page.goto("/#/lesson/basic-10/learn");
  await page.getByRole("button", { name: "Show Stepper" }).click();
  await expect(page.getByRole("button", { name: "Motion between steps" })).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  await expect(page.getByRole("button", { name: "Glow" })).toHaveCount(0);
  // Remembered on Home.
  await page.goto("/#/");
  await expect(page.getByRole("button", { name: "Glow" })).toHaveAttribute("aria-pressed", "false");
});

test("only Home glows: a course page and a lesson have no glow and no switch", async ({ page }) => {
  await fresh(page);
  for (const at of ["/#/course/basic", "/#/lesson/basic-10/learn"]) {
    await page.goto(at);
    await expect(page.locator("h1").first()).toBeVisible();
    await expect(page.getByRole("button", { name: "Glow" })).toHaveCount(0);
    await page.mouse.move(400, 300, { steps: 4 });
    await page.waitForTimeout(100);
    await expect(page.locator(".page-spot")).toBeHidden();
  }
});

test("with reduced motion and no choice yet, the glow starts off", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await fresh(page);
  await expect(page.getByRole("button", { name: "Glow" })).toHaveAttribute("aria-pressed", "false");
  await expect(page.locator(".page-spot")).toBeHidden();
  const card = page.locator(".course-card").first();
  const b = await card.boundingBox();
  if (!b) throw new Error("no card");
  await page.mouse.move(b.x + 100, b.y + 50, { steps: 4 });
  await page.waitForTimeout(100);
  expect(await card.evaluate((el) => el.style.getPropertyValue("--mx"))).toBe("");
});

test("Home turns from the welcome into a course card, and counts only finished steps", async ({
  page,
}) => {
  await fresh(page, "#/lesson/basic-10/learn");
  // Opening a lesson makes its course the one to continue, but completes nothing.
  await page.goto("/#/");
  await expect(page.getByRole("heading", { name: "Start learning today" })).toHaveCount(0);
  const card = page.locator(".continue-card");
  await expect(card.getByRole("heading", { level: 1 })).toHaveText("SQL Basic");
  await expect(card).not.toContainText("không chạy");
  await expect(card.locator(".continue-progress")).toContainText("0%");
  await expect(card.getByRole("link", { name: "Continue learning" })).toHaveAttribute(
    "href",
    /#\/course\/basic$/,
  );

  // Finishing Learn (one of the lesson's three steps) moves the course on a little.
  await page.goto("/#/lesson/basic-10/learn");
  await page.getByRole("link", { name: "Start the quiz" }).click();
  await page.goto("/#/");
  await expect(card.locator(".continue-progress")).toContainText("1%");
});

test("the Stepper beside Learn opens only when asked, and not again by itself", async ({
  page,
}) => {
  await fresh(page, "#/lesson/basic-10/learn");
  await expect(page.locator(".unit-stepper")).toBeHidden();
  const wide = (await page.locator(".unit-column").boundingBox())?.width ?? 0;
  await page.getByRole("button", { name: "Show Stepper" }).click();
  await expect(page.locator(".unit-stepper .result")).toBeVisible();
  expect((await page.locator(".unit-column").boundingBox())?.width ?? 0).toBeLessThan(wide);
  await page.getByRole("button", { name: "Hide Stepper" }).click();
  await expect(page.locator(".unit-stepper")).toBeHidden();
  // Shown or not, the next visit starts with the text alone.
  await page.getByRole("button", { name: "Show Stepper" }).click();
  await page.reload();
  await expect(page.locator(".unit-stepper")).toBeHidden();
  // Running an example opens it with that example.
  await page.getByRole("button", { name: "Run in Stepper" }).nth(1).click();
  await expect(page.locator(".unit-stepper")).toBeVisible();
  await expect(page.locator(".unit-stepper .pipeline")).toContainText("'an.nguyen@mail.vn'");
  // Its WHERE step draws its diagram.
  await page.locator(".unit-stepper").getByRole("button", { name: "Next step" }).click();
  await expect(page.locator(".unit-stepper .diagrams")).toBeVisible();
});

test("a lesson's sections are listed beside it, follow the reading, and fold with the Stepper", async ({
  page,
}) => {
  // The sections as the lesson file has them, so an edit to the lesson does not break this.
  const lesson = JSON.parse(
    fs.readFileSync(path.resolve("src/learn/lessons/basic-01.json"), "utf8"),
  );
  const titles: string[] = lesson.learn.blocks
    .filter((b: { heading?: string }) => b.heading)
    .map((b: { heading: string }) => b.heading);
  const last = titles[titles.length - 1];
  await fresh(page, "#/lesson/basic-01/learn");
  const rail = page.locator(".learn-contents.rail");
  await expect(rail.getByRole("button")).toHaveCount(titles.length);
  // The lesson opens on its story, before its first section: no section is lit yet.
  await expect(rail.locator('[aria-current="location"]')).toHaveCount(0);
  const second = titles[1];
  await rail.getByRole("button", { name: second, exact: true }).click();
  const heading = page.getByRole("heading", { name: second, exact: true });
  await expect(heading).toBeInViewport();
  await expect(rail.getByRole("button", { name: second, exact: true })).toHaveAttribute(
    "aria-current",
    "location",
  );
  // The rail stays in view as the lesson scrolls.
  await expect(rail).toBeInViewport();
  // Scrolled to the end, the short last section is lit, though its heading never reaches
  // the top third of the screen.
  await page.locator(".unit-body").evaluate((el) => el.scrollTo(0, el.scrollHeight));
  await expect(rail.getByRole("button", { name: last, exact: true })).toHaveAttribute(
    "aria-current",
    "location",
  );
  // With the Stepper open the rail folds into one Contents button over the text.
  await page.getByRole("button", { name: "Show Stepper" }).click();
  await expect(rail).toHaveCount(0);
  const folded = page.locator(".learn-contents.folded");
  await folded.getByRole("button", { name: "Contents" }).click();
  await folded.getByRole("button", { name: last, exact: true }).click();
  await expect(page.getByRole("heading", { name: last, exact: true })).toBeInViewport();
});

test("My activity shows the learner, a streak and XP earned only by finished steps", async ({
  page,
}) => {
  await page.goto("/");
  await page.evaluate(() => localStorage.removeItem("sqlstepper.days"));
  await fresh(page, "#/lesson/basic-10/learn");
  await page.goto("/#/");
  const card = page.locator(".activity-card");
  await expect(card.locator(".who-name")).toHaveText("admin");
  await expect(card.locator(".avatar")).toHaveText("A");
  // Opening a lesson earns nothing.
  await expect(card).toContainText("0 days");
  await expect(card).toContainText("0 XP");
  // Finishing Learn: a day in the streak and 10 XP.
  await page.goto("/#/lesson/basic-10/learn");
  await page.getByRole("link", { name: "Start the quiz" }).click();
  await page.goto("/#/");
  await expect(card).toContainText("1 day");
  await expect(card).toContainText("10 XP");
});

/** Every figure the lessons hold (spec 044), read from the lesson files. */
function lessonFigures(): { unit: string; index: number; figure: string; caption?: string }[] {
  const dir = path.resolve("src/learn/lessons");
  // In the browser tests' build a test lesson of the same id replaces the real one.
  const replaced = new Set(fs.readdirSync(path.resolve("e2e/fixtures/lessons")));
  return fs.readdirSync(dir).flatMap((file) => {
    if (replaced.has(file)) return [];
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

test("a lesson in the author's own format: an aside, a table, and what a solved result shows", async ({
  page,
}) => {
  await fresh(page, "#/lesson/basic-01/learn");
  // Its reading time, beside a clock, under the title (spec 047).
  await expect(page.locator(".unit-head .reading-time")).toContainText("5 phút đọc");
  await expect(page.locator(".unit-head .clock-icon")).toBeVisible();
  const note = page.locator(".lesson-note").first();
  await expect(note).toContainText("Bạn có biết?");
  const table = page.locator(".lesson-table").first();
  await expect(table.locator("th").first()).toHaveText("ngay_han");
  // The text column holds the table: the page itself does not scroll sideways.
  const wide = await page.evaluate(
    () => document.documentElement.scrollWidth > document.documentElement.clientWidth,
  );
  expect(wide).toBe(false);
  // What a result shows appears once the exercise is solved (on a test lesson).
  await page.goto("/#/lesson/basic-12/practice");
  await expect(page.locator(".exercise-explain")).toHaveCount(0);
  await typeQuery(page, "SELECT full_name, city FROM customers");
  await page.getByRole("button", { name: "Check my query" }).click();
  await expect(page.locator(".result-note")).toContainText("Correct");
  // Questions about the result come once the query is right; the exercise is solved, and
  // what follows it shown, once they are answered too (2026-11-05).
  await expect(page.locator(".exercise-explain")).toHaveCount(0);
  const asked = page.locator(".result-questions");
  await asked.getByLabel("Your answer").fill("14");
  await asked.getByText("Hà Nội").click();
  await asked.getByRole("button", { name: "Check my answers" }).click();
  await expect(asked.locator(".result-question.is-wrong")).toHaveCount(1);
  await asked.getByLabel("Your answer").fill("15");
  await asked.getByRole("button", { name: "Check my answers" }).click();
  await expect(page.locator(".exercise-explain")).toContainText("một dòng");
});
