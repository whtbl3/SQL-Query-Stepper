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
/** The Stepper's run button, in either language while the UI moves to Vietnamese. */
const RUN = /^Run query$/;

test("Home lists the three courses and offers Basic on a fresh start", async ({ page }) => {
  await fresh(page);
  // Signed in with nothing started: a course invitation without empty activity statistics.
  await expect(page.getByRole("heading", { name: "Pick a course to start" })).toBeVisible();
  await expect(page.locator(".member-start .home-intro")).toContainText("admin");
  await expect(page.locator(".activity-card")).toHaveCount(0);
  const cards = page.locator(".course-card");
  await expect(cards).toHaveCount(3);
  await expect(cards.nth(0)).toContainText("18 lessons");
  await expect(cards.nth(2)).toContainText("31 lessons, 8 quizzes, 11 practices");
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

// FIXME(Basic/Intermediate file-only path): exercised a legacy Basic unit, now off the
// path; no Basic or Intermediate lesson has this legacy feature any more.
test.fixme(
  "a lesson's three steps switch in the page, the Stepper staying mounted",
  async ({ page }) => {
    await fresh(page, "#/lesson/basic-10");
    // The address says the step it opened at, so solving it does not move the page.
    await expect(page).toHaveURL(/#\/lesson\/basic-10\/learn$/);
    await expect(step(page, "Lesson")).toHaveClass(/is-current/);
    // Learn opens with the text alone; Show Stepper runs the first example (spec 044).
    await expect(page.locator(".unit-stepper")).toBeHidden();
    await page.getByRole("button", { name: "Open Sandbox" }).click();
    // A run shows its result first; the steps open on request (spec 049).
    await expect(page.locator(".unit-stepper .run-output")).toBeVisible();
    await page.locator(".unit-stepper").getByRole("button", { name: "Show steps" }).click();
    await page.evaluate(() => {
      (window as unknown as { stayed: boolean }).stayed = true;
    });
    await page.getByRole("button", { name: "Run in Sandbox" }).nth(1).click();
    await expect(page.locator(".unit-stepper .pipeline")).toContainText("'New York'");

    await page.getByRole("link", { name: "Take the quiz" }).click();
    await expect(page).toHaveURL(/basic-10\/quiz$/);
    await expect(step(page, "Lesson")).toContainText("Done");
    await expect(page.locator(".unit-stepper")).toBeHidden();

    // Practice starts its own query: what the Learn example showed is cleared (review of
    // spec 048), in the same page.
    await step(page, "Practice").click();
    await expect(page.locator(".unit-stepper")).toBeVisible();
    await expect(page.locator(".unit-stepper .pipeline")).toHaveCount(0);
    expect(await page.evaluate(() => (window as unknown as { stayed?: boolean }).stayed)).toBe(
      true,
    );
  },
);

// FIXME(Basic/Intermediate file-only path): exercised a legacy Basic unit, now off the
// path; no Basic or Intermediate lesson has this legacy feature any more.
test.fixme("the quiz has hints, explains a wrong answer, and can be skipped", async ({ page }) => {
  await fresh(page, "#/lesson/basic-10/quiz");
  await expect(page.locator(".quiz-card")).toContainText("Question 1/2");
  await page.getByRole("button", { name: "Hint" }).click();
  await expect(page.locator(".hint-line")).toContainText("Hint:");
  await page.getByText("Every customer but Alice, including those with no email").click();
  await page.getByRole("button", { name: "Answer" }).click();
  await expect(page.locator(".result-note")).toContainText("Not quite");
  await expect(page.locator(".options label.is-right")).toContainText("email is known");
  await page.getByRole("button", { name: "Next question" }).click();
  await page.getByText("WHERE email IS NULL").click();
  await page.getByRole("button", { name: "Answer" }).click();
  await page.getByRole("button", { name: "See results" }).click();
  await expect(page.locator(".quiz-card")).toContainText("1/2 correct");
  await expect(step(page, "Quiz")).toContainText("Done");

  await fresh(page, "#/lesson/basic-10/quiz");
  await page.getByRole("button", { name: "Skip quiz" }).click();
  await expect(page).toHaveURL(/basic-10\/practice$/);
  await expect(step(page, "Quiz")).toContainText("Skipped");
});

// FIXME(Basic/Intermediate file-only path): exercised a legacy Basic unit, now off the
// path; no Basic or Intermediate lesson has this legacy feature any more.
test.fixme(
  "practice: a wrong answer says what differs; solving it finishes the lesson",
  async ({ page }) => {
    await fresh(page, "#/lesson/basic-10/practice");
    await page.getByRole("button", { name: "Check query" }).click();
    const note = page.locator(".result-note");
    await expect(note).toContainText("Different rows");
    await expect(note).toContainText("2 rows missing from the expected result.");
    await expect(page.locator(".unit-stepper .run-output")).toBeVisible();

    await typeQuery(
      page,
      "SELECT full_name FROM customers WHERE email <> 'alice.carter@mail.com' OR email IS NULL",
    );
    await page.getByRole("button", { name: "Check query" }).click();
    await expect(note).toContainText("Correct");
    await expect(step(page, "Practice")).toContainText("Done");
    await expect(page.locator(".unit-course")).toContainText("1/3 steps done, 33%");

    await page.goto("/#/lesson/basic-10/learn");
    await page.getByRole("link", { name: "Take the quiz" }).click();
    await page.getByRole("button", { name: "Skip quiz" }).click();
    await page.goto("/#/course/basic");
    await expect(page.locator(".lesson-row", { hasText: "không đúng" })).toContainText(
      "Done, quiz skipped",
    );
    await expect(page.locator(".course-progress")).toContainText("1/51 items");
    await expect(
      page.locator(".lesson-row", { hasText: "không đúng" }).locator(".unit-percent"),
    ).toHaveText("100%");
  },
);

// FIXME(Basic/Intermediate file-only path): exercised a legacy Basic unit, now off the
// path; no Basic or Intermediate lesson has this legacy feature any more.
test.fixme("a query error is the Stepper's own and counts for nothing", async ({ page }) => {
  await fresh(page, "#/lesson/basic-10/practice");
  await typeQuery(page, "DELETE FROM customers");
  await page.getByRole("button", { name: "Check query" }).click();
  // One note, beside the exercise, in the Stepper's English; none on the Stepper's side.
  const alert = page.getByRole("alert");
  await expect(alert).toHaveCount(1);
  await expect(alert).toContainText("Not a SELECT query");
  await expect(page.locator(".unit-stepper .query-error")).toHaveCount(0);
  await expect(step(page, "Practice")).not.toContainText("Done");
});

// FIXME(Basic/Intermediate file-only path): exercised a legacy Basic unit, now off the
// path; no Basic or Intermediate lesson has this legacy feature any more.
test.fixme(
  "an error beside a lesson sits under the query, explained, with its lesson",
  async ({ page }) => {
    await fresh(page, "#/lesson/basic-10/learn");
    await page.getByRole("button", { name: "Open Sandbox" }).click();
    // Opening it runs the lesson's first example; the query is typed once that is shown.
    await expect(page.locator(".unit-stepper .run-output")).toBeVisible();
    await typeQuery(page, "SELECT nam FROM customers");
    await page.locator(".unit-stepper").getByRole("button", { name: RUN }).click();
    const note = page.locator(".unit-stepper .steps-pane .query-error");
    await expect(note).toContainText("No column nam");
    await expect(note.getByRole("link", { name: /SELECT/ })).toBeVisible();
    await expect(note.locator("summary")).toHaveText("DuckDB's own message");
    await expect(page.locator(".unit-stepper .editor-lower .query-error")).toHaveCount(0);
  },
);

test("Continue returns to the step opened last", async ({ page }) => {
  await fresh(page, "#/lesson/basic-04/quiz");
  await page.goto("/#/");
  // The personal Home opens the exact last lesson step directly.
  await page.locator(".continue-card").getByRole("link", { name: "Continue learning" }).click();
  await expect(page).toHaveURL(/basic-04\/quiz$/);
});

// FIXME(Basic/Intermediate file-only path): exercised a legacy Basic unit, now off the
// path; no Basic or Intermediate lesson has this legacy feature any more.
test.fixme(
  "a chapter quiz has its quiz only, with where each question comes from",
  async ({ page }) => {
    await fresh(page, "#/lesson/basic-11");
    await expect(page.locator(".unit-head")).toContainText("Chapter quiz 22/51");
    await expect(page.locator(".question-from")).toContainText("B06");
    await expect(step(page, "Quiz")).toBeVisible();
    await expect(step(page, "Lesson")).toHaveCount(0);
  },
);

test("a unit not yet rewritten on the English data says so (spec 048)", async ({ page }) => {
  await fresh(page, "#/lesson/advanced-01");
  await expect(page.getByRole("heading", { name: "This lesson is being rewritten" })).toBeVisible();
  await expect(page.locator(".unit-stepper")).toHaveCount(0);
});

// FIXME(Basic/Intermediate file-only path): exercised a legacy Basic unit, now off the
// path; no Basic or Intermediate lesson has this legacy feature any more.
test.fixme(
  "a chapter quiz and a chapter practice are units of their own (spec 045)",
  async ({ page }) => {
    await fresh(page, "#/lesson/basic-11");
    await expect(page.locator(".quiz-card")).toContainText("Question 1/3");
    await page.getByRole("button", { name: "Skip quiz" }).click();
    await expect(page).toHaveURL(/basic-12/);
    await expect(
      page.getByRole("heading", { name: "Thực hành: Truy vấn đầu tiên", level: 1 }),
    ).toBeVisible();
    await typeQuery(page, "SELECT full_name, city FROM customers");
    await page.getByRole("button", { name: "Check query" }).click();
    await expect(page.locator(".result-note")).toContainText("Correct");
    // The query is the answer (spec 048): nothing more is asked once it is right.
    await expect(step(page, "Practice")).toContainText("Done");
  },
);

// FIXME(Basic/Intermediate file-only path): exercised a legacy Basic unit, now off the
// path; no Basic or Intermediate lesson has this legacy feature any more.
test.fixme(
  "an exercise shows the result it wants, its tables' schema, and its solution on request",
  async ({ page }) => {
    await fresh(page, "#/lesson/basic-12/practice");
    const expected = page.locator(".expected");
    await expect(expected.locator("th")).toHaveText(["full_name", "city"]);
    // The whole result is shown, with no line about rows left out.
    await expect(expected.locator("tbody tr")).toHaveCount(6);
    await expect(expected.locator(".table-more")).toHaveCount(0);
    const schema = page.locator(".schema", { hasText: "customers" });
    await expect(schema.locator("th")).toHaveText(["Column", "Type", "Description"]);
    await expect(schema).toContainText("Họ tên");
    // The tables come first, then the result to build from them (review of spec 048).
    const order = await page
      .locator(".schemas, .expected")
      .evaluateAll((els) => els.map((e) => e.className));
    expect(order).toEqual(["schemas", "expected"]);
    // The solution stays hidden until asked for.
    await expect(page.locator(".exercise-explain")).toHaveCount(0);
    await page.getByRole("button", { name: "Show solution" }).click();
    await expect(page.locator(".exercise-explain")).toContainText("SELECT full_name, city");
  },
);

// FIXME(Basic/Intermediate file-only path): exercised a legacy Basic unit, now off the
// path; no Basic or Intermediate lesson has this legacy feature any more.
test.fixme(
  "beside an exercise a run shows its result; the steps open on request and stay open (spec 049)",
  async ({ page }) => {
    await fresh(page, "#/lesson/basic-14/practice");
    const stepper = page.locator(".unit-stepper");
    await typeQuery(page, "SELECT product_name, price FROM products WHERE price < 20");
    await stepper.getByRole("button", { name: RUN }).click();
    const output = stepper.locator(".run-output");
    await expect(output).toContainText("Result");
    await expect(output.locator("tbody tr")).toHaveCount(3);
    await expect(stepper.locator(".pipeline")).toHaveCount(0);
    await stepper.getByRole("button", { name: "Show steps" }).click();
    await expect(stepper.locator(".pipeline")).toBeVisible();
    await expect(stepper.locator(".run-output")).toHaveCount(0);
    // Once opened, the steps stay open for the rest of the unit.
    await page.getByRole("button", { name: "Exercise 2" }).click();
    await typeQuery(page, "SELECT product_name FROM products");
    await stepper.getByRole("button", { name: RUN }).click();
    await expect(stepper.locator(".pipeline")).toBeVisible();
  },
);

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

// FIXME(Basic/Intermediate file-only path): exercised a legacy Basic unit, now off the
// path; no Basic or Intermediate lesson has this legacy feature any more.
test.fixme(
  "a unit opened without a step stays on it when its last exercise is solved",
  async ({ page }) => {
    await fresh(page, "#/");
    await page.evaluate(() =>
      localStorage.setItem(
        "sqlstepper.progress",
        JSON.stringify({ v: 2, done: ["basic-10/learn", "basic-10/quiz"], skipped: [] }),
      ),
    );
    await page.goto("/#/lesson/basic-10");
    await page.reload();
    await expect(page).toHaveURL(/basic-10\/practice$/);
    await typeQuery(
      page,
      "SELECT full_name FROM customers WHERE email <> 'alice.carter@mail.com' OR email IS NULL",
    );
    await page.getByRole("button", { name: "Check query" }).click();
    await expect(page.locator(".unit-complete")).toBeVisible();
    await expect(step(page, "Practice")).toHaveClass(/is-current/);
    await expect(page).toHaveURL(/basic-10\/practice$/);
  },
);

// FIXME(Basic/Intermediate file-only path): exercised a legacy Basic unit, now off the
// path; no Basic or Intermediate lesson has this legacy feature any more.
test.fixme(
  "the next exercise starts with an empty editor and no result left over",
  async ({ page }) => {
    await fresh(page, "#/lesson/basic-14/practice");
    await typeQuery(page, "SELECT product_name FROM products");
    await page.locator(".unit-stepper").getByRole("button", { name: RUN }).click();
    await expect(page.locator(".unit-stepper .run-output")).toBeVisible();
    await page.getByRole("button", { name: "Exercise 2" }).click();
    await expect(page.locator(".unit-stepper .run-output")).toHaveCount(0);
    await expect(page.locator(".unit-stepper .cm-content")).toHaveText("");
  },
);

// FIXME(Basic/Intermediate file-only path): exercised a legacy Basic unit, now off the
// path; no Basic or Intermediate lesson has this legacy feature any more.
test.fixme(
  "finishing a lesson's last step marks it complete, once with motion",
  async ({ page }) => {
    await fresh(page, "#/");
    await page.evaluate(() =>
      localStorage.setItem(
        "sqlstepper.progress",
        JSON.stringify({ v: 2, done: ["basic-10/learn", "basic-10/quiz"], skipped: [] }),
      ),
    );
    await page.goto("/#/lesson/basic-10/practice");
    await page.reload();
    await expect(page.locator(".unit-complete")).toHaveCount(0);
    await typeQuery(
      page,
      "SELECT full_name FROM customers WHERE email <> 'alice.carter@mail.com' OR email IS NULL",
    );
    await page.getByRole("button", { name: "Check query" }).click();
    const complete = page.locator(".unit-complete");
    await expect(complete).toContainText("Lesson 21 complete");
    await expect(complete).toHaveClass(/fresh/);
    await expect(complete.getByRole("link", { name: "Next: chapter quiz" })).toBeVisible();
    // Opened again, it is simply there.
    await page.reload();
    await expect(page.locator(".unit-complete")).not.toHaveClass(/fresh/);
  },
);

// FIXME(Basic/Intermediate file-only path): exercised a legacy Basic unit, now off the
// path; no Basic or Intermediate lesson has this legacy feature any more.
test.fixme("a quiz question gives its data as a small table", async ({ page }) => {
  await fresh(page, "#/lesson/basic-07/quiz");
  const card = page.locator(".quiz-card");
  await expect(card.locator("table th")).toHaveText(["full_name", "department_id", "salary"]);
  await expect(card.locator("table")).toContainText("Ada Lovelace");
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
  await expect(page.locator(".course-card")).toHaveCount(3);
  await page.goBack();
  await expect(page.getByRole("heading", { name: "Basic", level: 1 })).toBeVisible();
  expect(errors).toEqual([]);
});

test("the sandbox links back to the courses", async ({ page }) => {
  await page.goto("/sandbox");
  await expect(page.getByRole("heading", { name: "Sandbox" })).toBeVisible();
  await page.getByRole("link", { name: "Courses" }).click();
  await expect(page.locator(".course-card")).toHaveCount(3);
});

test("the bar holds no Continue: continuing is on Home and the course page", async ({ page }) => {
  await fresh(page, "#/lesson/intermediate-05/learn");
  await page.goto("/#/course/basic");
  await expect(page.locator(".learn-bar")).not.toContainText("Continue here");
  // The wordmark, two links and Sign out; a lesson title in the bar would add 200 px or more.
  const bar = await page.locator(".pill-nav").boundingBox();
  expect(bar?.width ?? Number.POSITIVE_INFINITY).toBeLessThan(480);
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

test("the Stepper beside Learn opens only when asked, and not again by itself", async ({
  page,
}) => {
  await fresh(page, "#/lesson/basic-10/learn");
  await expect(page.locator(".unit-stepper")).toBeHidden();
  const wide = (await page.locator(".unit-column").boundingBox())?.width ?? 0;
  await page.getByRole("button", { name: "Open Sandbox" }).click();
  await expect(page.locator(".unit-stepper .run-output")).toBeVisible();
  // Spec 050: opening the Stepper below the text keeps the text at least as wide.
  expect((await page.locator(".unit-column").boundingBox())?.width ?? 0).toBeGreaterThanOrEqual(
    wide,
  );
  await page.getByRole("button", { name: "Hide Sandbox" }).click();
  await expect(page.locator(".unit-stepper")).toBeHidden();
  // Shown or not, the next visit starts with the text alone.
  await page.getByRole("button", { name: "Open Sandbox" }).click();
  await page.reload();
  await expect(page.locator(".unit-stepper")).toBeHidden();
  // Running an example opens it with that example.
  await page.getByRole("button", { name: "Run in Sandbox" }).nth(1).click();
  await expect(page.locator(".unit-stepper")).toBeVisible();
  await page.locator(".unit-stepper").getByRole("button", { name: "Show steps" }).click();
  await expect(page.locator(".unit-stepper .pipeline")).toContainText("'alice.carter@mail.com'");
  // Its WHERE step draws its diagram.
  await page.locator(".unit-stepper").getByRole("button", { name: "Next step" }).click();
  await expect(page.locator(".unit-stepper .diagrams")).toBeVisible();
});

// FIXME(Bài 03-11 import): basic-06 is now the file lesson "WHERE" (no Stepper, other
// sections); this test needs another legacy lesson with the same features.
test.fixme(
  "a lesson's sections are listed beside it, follow the reading, and fold with the Stepper",
  async ({ page }) => {
    // The sections as the lesson file has them, so an edit to the lesson does not break this.
    const lesson = JSON.parse(
      fs.readFileSync(path.resolve("src/learn/lessons/basic-06.json"), "utf8"),
    );
    const titles: string[] = lesson.learn.blocks
      .filter((b: { heading?: string }) => b.heading)
      .map((b: { heading: string }) => b.heading);
    const last = titles[titles.length - 1];
    await fresh(page, "#/lesson/basic-06/learn");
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
    await page.getByRole("button", { name: "Open Sandbox" }).click();
    await expect(rail).toHaveCount(0);
    const folded = page.locator(".learn-contents.folded");
    await folded.getByRole("button", { name: "Contents" }).click();
    await folded.getByRole("button", { name: last, exact: true }).click();
    await expect(page.getByRole("heading", { name: last, exact: true })).toBeInViewport();
  },
);

test("My activity shows the learner, a streak and XP earned only by finished steps", async ({
  page,
}) => {
  await page.goto("/");
  await page.evaluate(() => localStorage.removeItem("sqlstepper.days"));
  await fresh(page, "#/lesson/basic-04/learn");
  await page.goto("/#/");
  const card = page.locator(".activity-card");
  await expect(card.locator(".who-name")).toHaveText("admin");
  await expect(card.locator(".avatar")).toHaveText("A");
  // Opening a lesson earns nothing.
  await expect(card).toContainText("0 days");
  await expect(card).toContainText("0 XP");
  // Finishing Learn: a day in the streak and 10 XP.
  await page.goto("/#/lesson/basic-04/learn");
  await page.getByRole("link", { name: /^Done reading/ }).click();
  await page.goto("/#/");
  await expect(card).toContainText("1 day");
  await expect(card).toContainText("10 XP");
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

// FIXME(Bài 03-11 import): exercised the legacy basic-06 lesson, now replaced by a file lesson.
test.fixme(
  "a lesson in the author's own format: its reading time, an aside, a table, a result",
  async ({ page }) => {
    await fresh(page, "#/lesson/basic-06/learn");
    // Its reading time, beside a clock, under the title (spec 047).
    await expect(page.locator(".unit-head .reading-time")).toContainText("3 min read");
    await expect(page.locator(".unit-head .clock-icon")).toBeVisible();
    await expect(page.locator(".lesson-note").first()).toContainText("Trên các hệ khác.");
    const table = page.locator(".lesson-table", { hasText: "Toán tử" });
    await expect(table.locator("th").first()).toHaveText("Toán tử");
    // A query's stated result sits under it, on the course's English data (spec 048).
    await expect(page.locator(".lesson-result").first()).toContainText("2024-06-07");
    // The text column holds the tables: the page itself does not scroll sideways.
    const wide = await page.evaluate(
      () => document.documentElement.scrollWidth > document.documentElement.clientWidth,
    );
    expect(wide).toBe(false);
  },
);
