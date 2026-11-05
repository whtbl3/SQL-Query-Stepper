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
const RUN = /^(Run query|Chạy câu lệnh)$/;

test("Home lists the three courses and offers Basic on a fresh start", async ({ page }) => {
  await fresh(page);
  // Signed in with nothing started: an invitation beside My Activity.
  await expect(page.getByRole("heading", { name: "Bắt đầu học hôm nay" })).toBeVisible();
  await expect(page.locator(".activity-card .who-name")).toHaveText("admin");
  const cards = page.locator(".course-card");
  await expect(cards).toHaveCount(3);
  await expect(cards.nth(0)).toContainText("29 bài học, 5 quiz chương và 16 thực hành chương");
  await expect(cards.nth(2)).toContainText("31 bài học, 8 quiz chương và 11 thực hành chương");
  // A fresh start is a welcome, not an empty Continue card.
  await expect(page.getByText("Học tiếp")).toHaveCount(0);
  await expect(page.locator(".hero .progress")).toHaveCount(0);
  await page.getByRole("link", { name: "Bắt đầu" }).click();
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
  await expect(where.locator(".quiz-row .unit-kind")).toHaveText("Quiz chương");
  await expect(page.locator(".lesson-row").first()).toContainText("Bắt đầu ở đây");
  const nullLesson = page.locator(".lesson-row", { hasText: "không đúng" });
  await expect(nullLesson.locator(".unit-percent")).toHaveText("0%");
});

test("a lesson's three steps switch in the page, the Stepper staying mounted", async ({ page }) => {
  await fresh(page, "#/lesson/basic-10");
  // The address says the step it opened at, so solving it does not move the page.
  await expect(page).toHaveURL(/#\/lesson\/basic-10\/learn$/);
  await expect(step(page, "Bài học")).toHaveClass(/is-current/);
  // Learn opens with the text alone; Show Stepper runs the first example (spec 044).
  await expect(page.locator(".unit-stepper")).toBeHidden();
  await page.getByRole("button", { name: "Mở Stepper" }).click();
  // A run shows its result first; the steps open on request (spec 049).
  await expect(page.locator(".unit-stepper .run-output")).toBeVisible();
  await page.locator(".unit-stepper").getByRole("button", { name: "Xem từng bước" }).click();
  await page.evaluate(() => {
    (window as unknown as { stayed: boolean }).stayed = true;
  });
  await page.getByRole("button", { name: "Chạy trong Stepper" }).nth(1).click();
  await expect(page.locator(".unit-stepper .pipeline")).toContainText("'New York'");

  await page.getByRole("link", { name: "Làm quiz" }).click();
  await expect(page).toHaveURL(/basic-10\/quiz$/);
  await expect(step(page, "Bài học")).toContainText("Xong");
  await expect(page.locator(".unit-stepper")).toBeHidden();

  // Practice starts its own query: what the Learn example showed is cleared (review of
  // spec 048), in the same page.
  await step(page, "Thực hành").click();
  await expect(page.locator(".unit-stepper")).toBeVisible();
  await expect(page.locator(".unit-stepper .pipeline")).toHaveCount(0);
  expect(await page.evaluate(() => (window as unknown as { stayed?: boolean }).stayed)).toBe(true);
});

test("the quiz has hints, explains a wrong answer, and can be skipped", async ({ page }) => {
  await fresh(page, "#/lesson/basic-10/quiz");
  await expect(page.locator(".quiz-card")).toContainText("Câu 1/2");
  await page.getByRole("button", { name: "Gợi ý" }).click();
  await expect(page.locator(".hint-line")).toContainText("Gợi ý:");
  await page.getByText("Every customer but Alice, including those with no email").click();
  await page.getByRole("button", { name: "Trả lời" }).click();
  await expect(page.locator(".result-note")).toContainText("Chưa đúng");
  await expect(page.locator(".options label.is-right")).toContainText("email is known");
  await page.getByRole("button", { name: "Câu tiếp theo" }).click();
  await page.getByText("WHERE email IS NULL").click();
  await page.getByRole("button", { name: "Trả lời" }).click();
  await page.getByRole("button", { name: "Xem kết quả" }).click();
  await expect(page.locator(".quiz-card")).toContainText("Đúng 1/2 câu");
  await expect(step(page, "Quiz")).toContainText("Xong");

  await fresh(page, "#/lesson/basic-10/quiz");
  await page.getByRole("button", { name: "Bỏ qua quiz" }).click();
  await expect(page).toHaveURL(/basic-10\/practice$/);
  await expect(step(page, "Quiz")).toContainText("Bỏ qua");
});

test("practice: a wrong answer says what differs; solving it finishes the lesson", async ({
  page,
}) => {
  await fresh(page, "#/lesson/basic-10/practice");
  await page.getByRole("button", { name: "Kiểm tra câu lệnh" }).click();
  const note = page.locator(".result-note");
  await expect(note).toContainText("Khác dòng");
  await expect(note).toContainText("Thiếu 2 dòng so với kết quả cần có.");
  await expect(page.locator(".unit-stepper .run-output")).toBeVisible();

  await typeQuery(
    page,
    "SELECT full_name FROM customers WHERE email <> 'alice.carter@mail.com' OR email IS NULL",
  );
  await page.getByRole("button", { name: "Kiểm tra câu lệnh" }).click();
  await expect(note).toContainText("Đúng rồi");
  await expect(step(page, "Thực hành")).toContainText("Xong");
  await expect(page.locator(".unit-course")).toContainText("Xong 1/3 bước, 33%");

  await page.goto("/#/lesson/basic-10/learn");
  await page.getByRole("link", { name: "Làm quiz" }).click();
  await page.getByRole("button", { name: "Bỏ qua quiz" }).click();
  await page.goto("/#/course/basic");
  await expect(page.locator(".lesson-row", { hasText: "không đúng" })).toContainText(
    "Xong, bỏ qua quiz",
  );
  await expect(page.locator(".course-progress")).toContainText("Xong 1/50");
  await expect(
    page.locator(".lesson-row", { hasText: "không đúng" }).locator(".unit-percent"),
  ).toHaveText("100%");
});

test("a query error is the Stepper's own and counts for nothing", async ({ page }) => {
  await fresh(page, "#/lesson/basic-10/practice");
  await typeQuery(page, "DELETE FROM customers");
  await page.getByRole("button", { name: "Kiểm tra câu lệnh" }).click();
  // One note, beside the exercise, in Vietnamese (spec 049); none on the Stepper's side.
  const alert = page.getByRole("alert");
  await expect(alert).toHaveCount(1);
  await expect(alert).toContainText("Không phải câu SELECT");
  await expect(page.locator(".unit-stepper .query-error")).toHaveCount(0);
  await expect(step(page, "Thực hành")).not.toContainText("Xong");
});

test("an error beside a lesson sits under the query, explained, with its lesson", async ({
  page,
}) => {
  await fresh(page, "#/lesson/basic-06/learn");
  await page.getByRole("button", { name: "Mở Stepper" }).click();
  // Opening it runs the lesson's first example; the query is typed once that is shown.
  await expect(page.locator(".unit-stepper .run-output")).toBeVisible();
  await typeQuery(page, "SELECT nam FROM customers");
  await page.locator(".unit-stepper").getByRole("button", { name: RUN }).click();
  const note = page.locator(".unit-stepper .steps-pane .query-error");
  await expect(note).toContainText("Không có cột nam");
  await expect(note.getByRole("link", { name: "SELECT lấy cột và dòng" })).toBeVisible();
  await expect(note.locator("summary")).toHaveText("Thông báo gốc của DuckDB");
  await expect(page.locator(".unit-stepper .editor-lower .query-error")).toHaveCount(0);
});

test("Continue returns to the step opened last", async ({ page }) => {
  await fresh(page, "#/lesson/basic-10/quiz");
  await page.goto("/#/");
  // Home's card opens the course; the course page's Continue opens the step.
  await page.getByRole("link", { name: "Học tiếp" }).click();
  await expect(page).toHaveURL(/#\/course\/basic$/);
  await page.locator(".course-progress").getByRole("link", { name: "Học tiếp" }).click();
  await expect(page).toHaveURL(/basic-10\/quiz$/);
});

test("a chapter quiz has its quiz only, with where each question comes from", async ({ page }) => {
  await fresh(page, "#/lesson/basic-11");
  await expect(page.locator(".unit-head")).toContainText("Quiz chương 11/50");
  await expect(page.locator(".question-from")).toContainText("B06");
  await expect(step(page, "Quiz")).toBeVisible();
  await expect(step(page, "Bài học")).toHaveCount(0);
});

test("a unit not yet rewritten on the English data says so (spec 048)", async ({ page }) => {
  await fresh(page, "#/lesson/basic-21");
  await expect(page.getByRole("heading", { name: "Bài này đang được viết lại" })).toBeVisible();
  await expect(page.locator(".unit-stepper")).toHaveCount(0);
});

test("a chapter quiz and a chapter practice are units of their own (spec 045)", async ({
  page,
}) => {
  await fresh(page, "#/lesson/basic-11");
  await expect(page.locator(".quiz-card")).toContainText("Câu 1/3");
  await page.getByRole("button", { name: "Bỏ qua quiz" }).click();
  await expect(page).toHaveURL(/basic-12/);
  await expect(
    page.getByRole("heading", { name: "Thực hành: Truy vấn đầu tiên", level: 1 }),
  ).toBeVisible();
  await typeQuery(page, "SELECT full_name, city FROM customers");
  await page.getByRole("button", { name: "Kiểm tra câu lệnh" }).click();
  await expect(page.locator(".result-note")).toContainText("Đúng rồi");
  // The query is the answer (spec 048): nothing more is asked once it is right.
  await expect(step(page, "Thực hành")).toContainText("Xong");
});

test("an exercise shows the result it wants, its tables' schema, and its solution on request", async ({
  page,
}) => {
  await fresh(page, "#/lesson/basic-12/practice");
  const expected = page.locator(".expected");
  await expect(expected.locator("th")).toHaveText(["full_name", "city"]);
  // The whole result is shown, with no line about rows left out.
  await expect(expected.locator("tbody tr")).toHaveCount(6);
  await expect(expected.locator(".table-more")).toHaveCount(0);
  const schema = page.locator(".schema", { hasText: "customers" });
  await expect(schema.locator("th")).toHaveText(["Cột", "Kiểu", "Mô tả"]);
  await expect(schema).toContainText("Họ tên");
  // The tables come first, then the result to build from them (review of spec 048).
  const order = await page
    .locator(".schemas, .expected")
    .evaluateAll((els) => els.map((e) => e.className));
  expect(order).toEqual(["schemas", "expected"]);
  // The solution stays hidden until asked for.
  await expect(page.locator(".exercise-explain")).toHaveCount(0);
  await page.getByRole("button", { name: "Xem lời giải" }).click();
  await expect(page.locator(".exercise-explain")).toContainText("SELECT full_name, city");
});

test("beside an exercise a run shows its result; the steps open on request and stay open (spec 049)", async ({
  page,
}) => {
  await fresh(page, "#/lesson/basic-14/practice");
  const stepper = page.locator(".unit-stepper");
  await typeQuery(page, "SELECT product_name, price FROM products WHERE price < 20");
  await stepper.getByRole("button", { name: RUN }).click();
  const output = stepper.locator(".run-output");
  await expect(output).toContainText("Kết quả");
  await expect(output.locator("tbody tr")).toHaveCount(3);
  await expect(stepper.locator(".pipeline")).toHaveCount(0);
  await stepper.getByRole("button", { name: "Xem từng bước" }).click();
  await expect(stepper.locator(".pipeline")).toBeVisible();
  await expect(stepper.locator(".run-output")).toHaveCount(0);
  // Once opened, the steps stay open for the rest of the unit.
  await page.getByRole("button", { name: "Bài 2" }).click();
  await typeQuery(page, "SELECT product_name FROM products");
  await stepper.getByRole("button", { name: RUN }).click();
  await expect(stepper.locator(".pipeline")).toBeVisible();
});

test("no old English is left on Home, a lesson, an exercise or the Stepper (spec 049)", async ({
  page,
}) => {
  const OLD = [
    "Run query",
    "Purpose",
    "Next step",
    "Read ",
    "Kept ",
    "Start from",
    "Keep the",
    "rows read",
    "Rows read",
    "Continue learning",
    "Start learning",
    "Not started",
    "In progress",
    "No content yet",
    "Contents",
    "Sign in",
    "Sign out",
    "Show all",
    "Diagram",
    "Hide removed",
    "the condition",
    " is TRUE",
    " is FALSE",
    "Slow",
    "Fast",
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
  await page.goto("/#/lesson/basic-14/practice");
  const stepper = page.locator(".unit-stepper");
  await typeQuery(page, "SELECT product_name FROM products WHERE price < 20 ORDER BY price");
  await stepper.getByRole("button", { name: RUN }).click();
  await stepper.getByRole("button", { name: "Xem từng bước" }).click();
  await expect(stepper.locator(".pipeline")).toBeVisible();
  await check();
  await stepper.getByRole("button", { name: "Bước sau" }).click();
  await check();
});

test("a unit opened without a step stays on it when its last exercise is solved", async ({
  page,
}) => {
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
  await page.getByRole("button", { name: "Kiểm tra câu lệnh" }).click();
  await expect(page.locator(".unit-complete")).toBeVisible();
  await expect(step(page, "Thực hành")).toHaveClass(/is-current/);
  await expect(page).toHaveURL(/basic-10\/practice$/);
});

test("the next exercise starts with an empty editor and no result left over", async ({ page }) => {
  await fresh(page, "#/lesson/basic-14/practice");
  await typeQuery(page, "SELECT product_name FROM products");
  await page.locator(".unit-stepper").getByRole("button", { name: RUN }).click();
  await expect(page.locator(".unit-stepper .run-output")).toBeVisible();
  await page.getByRole("button", { name: "Bài 2" }).click();
  await expect(page.locator(".unit-stepper .run-output")).toHaveCount(0);
  await expect(page.locator(".unit-stepper .cm-content")).toHaveText("");
});

test("finishing a lesson's last step marks it complete, once with motion", async ({ page }) => {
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
  await page.getByRole("button", { name: "Kiểm tra câu lệnh" }).click();
  const complete = page.locator(".unit-complete");
  await expect(complete).toContainText("Hoàn thành bài 10");
  await expect(complete).toHaveClass(/fresh/);
  await expect(complete.getByRole("link", { name: "Tiếp: quiz chương" })).toBeVisible();
  // Opened again, it is simply there.
  await page.reload();
  await expect(page.locator(".unit-complete")).not.toHaveClass(/fresh/);
});

test("a quiz question gives its data as a small table", async ({ page }) => {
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
  await expect(page.locator(".lesson-row", { hasText: "WHERE lọc dữ liệu" })).toContainText(
    "Đang học",
  );
  const stored = await page.evaluate(() => localStorage.getItem("sqlstepper.progress"));
  expect(JSON.parse(stored ?? "{}")).toMatchObject({ v: 2, done: ["basic-06/learn"] });
});

test("the knowledge map puts lessons on their clause and marks the next one", async ({ page }) => {
  await fresh(page, "#/lesson/basic-10");
  await page.goto("/#/course/basic/map");
  const where = page.locator(".station", {
    has: page.locator(".station-name", { hasText: "WHERE" }),
  });
  await expect(where.locator(".map-chip.is-current")).toContainText("Học tiếp ở đây");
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
  await page.getByRole("link", { name: "Làm quiz" }).click();
  await step(page, "Thực hành").click();
  await page.locator(".crumbs a").click();
  await expect(page.getByRole("heading", { name: "Basic", level: 1 })).toBeVisible();
  await page.getByRole("link", { name: "Khóa học", exact: true }).click();
  await expect(page.locator(".course-card")).toHaveCount(3);
  await page.goBack();
  await expect(page.getByRole("heading", { name: "Basic", level: 1 })).toBeVisible();
  expect(errors).toEqual([]);
});

test("the sandbox links back to the courses", async ({ page }) => {
  await page.goto("/sandbox");
  await expect(page.getByRole("heading", { name: "SQL Query Stepper" })).toBeVisible();
  await page.getByRole("link", { name: "Khóa học" }).click();
  await expect(page.locator(".course-card")).toHaveCount(3);
});

test("the bar holds no Continue: continuing is on Home and the course page", async ({ page }) => {
  await fresh(page, "#/lesson/intermediate-05/learn");
  await page.goto("/#/course/basic");
  await expect(page.locator(".learn-bar")).not.toContainText("Học tiếp");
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
  const glow = page.getByRole("button", { name: "Hiệu ứng sáng" });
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
  await page.getByRole("button", { name: "Mở Stepper" }).click();
  await page.locator(".unit-stepper").getByRole("button", { name: "Xem từng bước" }).click();
  await expect(page.getByRole("button", { name: "Chuyển động giữa các bước" })).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  await expect(page.getByRole("button", { name: "Hiệu ứng sáng" })).toHaveCount(0);
  // Remembered on Home.
  await page.goto("/#/");
  await expect(page.getByRole("button", { name: "Hiệu ứng sáng" })).toHaveAttribute(
    "aria-pressed",
    "false",
  );
});

test("only Home glows: a course page and a lesson have no glow and no switch", async ({ page }) => {
  await fresh(page);
  for (const at of ["/#/course/basic", "/#/lesson/basic-10/learn"]) {
    await page.goto(at);
    await expect(page.locator("h1").first()).toBeVisible();
    await expect(page.getByRole("button", { name: "Hiệu ứng sáng" })).toHaveCount(0);
    await page.mouse.move(400, 300, { steps: 4 });
    await page.waitForTimeout(100);
    await expect(page.locator(".page-spot")).toBeHidden();
  }
});

test("with reduced motion and no choice yet, the glow starts off", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await fresh(page);
  await expect(page.getByRole("button", { name: "Hiệu ứng sáng" })).toHaveAttribute(
    "aria-pressed",
    "false",
  );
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
  await expect(page.getByRole("heading", { name: "Bắt đầu học hôm nay" })).toHaveCount(0);
  const card = page.locator(".continue-card");
  await expect(card.getByRole("heading", { level: 1 })).toHaveText("SQL Basic");
  await expect(card).not.toContainText("không chạy");
  await expect(card.locator(".continue-progress")).toContainText("0%");
  await expect(card.getByRole("link", { name: "Học tiếp" })).toHaveAttribute(
    "href",
    /#\/course\/basic$/,
  );

  // Finishing Learn (one of the lesson's three steps) moves the course on a little.
  await page.goto("/#/lesson/basic-10/learn");
  await page.getByRole("link", { name: "Làm quiz" }).click();
  await page.goto("/#/");
  await expect(card.locator(".continue-progress")).toContainText("1%");
});

test("the Stepper beside Learn opens only when asked, and not again by itself", async ({
  page,
}) => {
  await fresh(page, "#/lesson/basic-10/learn");
  await expect(page.locator(".unit-stepper")).toBeHidden();
  const wide = (await page.locator(".unit-column").boundingBox())?.width ?? 0;
  await page.getByRole("button", { name: "Mở Stepper" }).click();
  await expect(page.locator(".unit-stepper .run-output")).toBeVisible();
  expect((await page.locator(".unit-column").boundingBox())?.width ?? 0).toBeLessThan(wide);
  await page.getByRole("button", { name: "Ẩn Stepper" }).click();
  await expect(page.locator(".unit-stepper")).toBeHidden();
  // Shown or not, the next visit starts with the text alone.
  await page.getByRole("button", { name: "Mở Stepper" }).click();
  await page.reload();
  await expect(page.locator(".unit-stepper")).toBeHidden();
  // Running an example opens it with that example.
  await page.getByRole("button", { name: "Chạy trong Stepper" }).nth(1).click();
  await expect(page.locator(".unit-stepper")).toBeVisible();
  await page.locator(".unit-stepper").getByRole("button", { name: "Xem từng bước" }).click();
  await expect(page.locator(".unit-stepper .pipeline")).toContainText("'alice.carter@mail.com'");
  // Its WHERE step draws its diagram.
  await page.locator(".unit-stepper").getByRole("button", { name: "Bước sau" }).click();
  await expect(page.locator(".unit-stepper .diagrams")).toBeVisible();
});

test("a lesson's sections are listed beside it, follow the reading, and fold with the Stepper", async ({
  page,
}) => {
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
  await page.getByRole("button", { name: "Mở Stepper" }).click();
  await expect(rail).toHaveCount(0);
  const folded = page.locator(".learn-contents.folded");
  await folded.getByRole("button", { name: "Mục lục" }).click();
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
  await expect(card).toContainText("0 ngày");
  await expect(card).toContainText("0 XP");
  // Finishing Learn: a day in the streak and 10 XP.
  await page.goto("/#/lesson/basic-10/learn");
  await page.getByRole("link", { name: "Làm quiz" }).click();
  await page.goto("/#/");
  await expect(card).toContainText("1 ngày");
  await expect(card).toContainText("10 XP");
});

/** Every figure the lessons hold (spec 044), read from the lesson files. */
function lessonFigures(): { unit: string; index: number; figure: string; caption?: string }[] {
  const dir = path.resolve("src/learn/lessons");
  // In the browser tests' build a test lesson of the same id replaces the real one.
  const replaced = new Set(fs.readdirSync(path.resolve("e2e/fixtures/lessons")));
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

test("a lesson in the author's own format: its reading time, an aside, a table, a result", async ({
  page,
}) => {
  await fresh(page, "#/lesson/basic-06/learn");
  // Its reading time, beside a clock, under the title (spec 047).
  await expect(page.locator(".unit-head .reading-time")).toContainText("3 phút đọc");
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
});
