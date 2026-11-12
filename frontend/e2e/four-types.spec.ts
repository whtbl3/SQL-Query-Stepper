import { expect, test } from "@playwright/test";

/** The four exercise types end to end, on the handoff's template lesson imported for the run
 *  (scripts in the handoff report): shown, submitted, graded by the server, retried, and the
 *  progress kept. The lesson replaces legacy basic-05, so its progress keys are basic-05/…. */
test.skip(process.env.CHALKLINE_FOUR_TYPES !== "1", "Runs only with the template imported");

const progress = (page: import("@playwright/test").Page) =>
  page.evaluate(() => JSON.parse(localStorage.getItem("sqlstepper.progress") ?? "{}"));

test("quiz: single choice, true/false, multiple select, prediction and matching", async ({
  page,
}) => {
  await page.goto("/#/lesson/basic-05/quiz");
  const card = page.locator(".quiz-card");
  const answer = page.getByRole("button", { name: "Trả lời" });
  const next = page.getByRole("button", { name: /Câu tiếp theo|Xem kết quả/ });

  // Single choice, with its hint revealed on request.
  await expect(card).toContainText("AS trong SELECT dùng để làm gì?");
  await card.getByRole("button", { name: "Xem gợi ý" }).click();
  await expect(card).toContainText("Gợi ý: Nghĩ tới tiêu đề cột");
  await card.getByText("Đặt tên cho cột kết quả").click();
  await answer.click();
  await expect(card.locator(".result-note")).toContainText("Đúng rồi");
  await next.click();

  // True/false, answered wrong first: the reason, then a retry.
  await card.getByText("Đúng", { exact: true }).click();
  await answer.click();
  await expect(card.locator(".result-note")).toContainText("Chưa đúng");
  await card.getByRole("button", { name: "Thử lại" }).click();
  await card.getByText("Sai", { exact: true }).click();
  await answer.click();
  await expect(card.locator(".result-note")).toContainText("Đúng rồi");
  await next.click();

  // Multiple select: checkboxes; one missing is not right, and the key is not given away.
  await expect(card.locator('input[type="checkbox"]')).toHaveCount(4);
  await card.getByText("Có thể tính toán trên cột số").click();
  await answer.click();
  const note = card.locator(".result-note");
  await expect(note).toContainText("Bạn chọn đúng 1/2 đáp án");
  await expect(note).not.toContainText("không đổi dữ liệu trong bảng");
  await card.getByRole("button", { name: "Thử lại" }).click();
  await card.getByText("Có thể đặt tên bằng AS").click();
  await answer.click();
  await expect(note).toContainText("Đúng rồi");
  await next.click();

  // Predict the output.
  await expect(card.locator(".quiz-sql")).toContainText("double_price");
  await card.getByText("2 cột").click();
  await answer.click();
  await expect(note).toContainText("Đúng rồi");
  await next.click();

  // Matching: the right column as authored pairs nothing right; moved into place, it does.
  await expect(card.locator(".matching-row")).toHaveCount(2);
  await answer.click();
  await expect(note).toContainText("Đúng 0/2 cặp");
  await card.getByRole("button", { name: "Thử lại" }).click();
  await card.getByRole("button", { name: "Đưa “Cột tên gia” xuống" }).click();
  await answer.click();
  await expect(note).toContainText("Đúng rồi");
  await next.click();

  // The score counts first answers; the quiz is recorded done.
  await expect(card).toContainText("Đúng 2/5 câu");
  expect((await progress(page)).done).toContain("basic-05/quiz");
});

// FIXME(Practice is SQL only): choice exercises no longer go in Practice, and the template
// package no longer has them; the renderer still supports the type.
test.fixme(
  "practice: SQL coding, single choice, multiple select and matching",
  async ({ page }) => {
    await page.goto("/#/lesson/basic-05/practice");
    // The practice opens once its quiz is done: mark it done once the page has settled.
    await expect(page.getByText("Làm xong quiz trước đã")).toBeVisible();
    await page.evaluate(() => {
      const p = JSON.parse(localStorage.getItem("sqlstepper.progress") ?? "{}");
      p.done = [...new Set([...(p.done ?? []), "basic-05/quiz"])];
      p.skipped ??= [];
      p.v = 2;
      localStorage.setItem("sqlstepper.progress", JSON.stringify(p));
    });
    await page.reload();
    const shown = page.locator('[data-content-block="exercise"]:visible');
    await expect(page.locator('[data-content-block="exercise"]')).toHaveCount(4);

    // 1. SQL coding, as it always was.
    await shown.locator(".cm-content").click();
    await page.keyboard.press("ControlOrMeta+a");
    await page.keyboard.type("SELECT product_id, unit_price * 2 AS double_price FROM products;");
    await shown.getByRole("button", { name: /Nộp bài/ }).click();
    await expect(shown.locator("output")).toContainText("Chính xác");
    await shown.getByRole("button", { name: /Tiếp tục/ }).click();

    // 2. Single choice.
    await expect(shown).toHaveAttribute("data-exercise-type", "multiple_choice");
    await shown.getByText("double_price", { exact: true }).click();
    await shown.getByRole("button", { name: "Nộp bài" }).click();
    await expect(shown.locator("output")).toContainText("Chính xác");
    await shown.getByRole("button", { name: /Tiếp tục/ }).click();

    // 3. Multiple select: a wrong pick, a retry, then all three.
    await expect(shown).toHaveAttribute("data-exercise-type", "multiple_select");
    await shown.getByText("price * 2", { exact: true }).click();
    await shown.getByRole("button", { name: "Nộp bài" }).click();
    await expect(shown.locator("output")).toContainText("Chưa đúng");
    await expect(shown.getByRole("button", { name: /Tiếp tục/ })).toHaveCount(0);
    await shown.getByRole("button", { name: "Thử lại" }).click();
    await shown.getByText("price * 2", { exact: true }).click();
    for (const text of ["unit_price * 2", "unit_price + 10", "UPPER(name)"])
      await shown.getByText(text, { exact: true }).click();
    await shown.getByRole("button", { name: "Nộp bài" }).click();
    await expect(shown.locator("output")).toContainText("Chính xác");
    await shown.getByRole("button", { name: /Tiếp tục/ }).click();

    // 4. Matching, with a spare item on the right: put "Bảng đọc dữ liệu" two places down.
    await expect(shown).toHaveAttribute("data-exercise-type", "matching");
    await expect(shown.locator(".matching-row.spare")).toHaveCount(1);
    await shown.getByRole("button", { name: "Xem gợi ý" }).click();
    await expect(shown).toContainText("không dùng tới");
    const down = shown.getByRole("button", { name: "Đưa “Bảng đọc dữ liệu” xuống" });
    await down.click();
    await down.click();
    await shown.getByRole("button", { name: "Nộp bài" }).click();
    await expect(shown.locator("output")).toContainText("Chính xác");
    await shown.getByRole("button", { name: /Xem kết quả/ }).click();

    // The practice is complete, and every exercise and the step are kept.
    await expect(page.getByText("Hoàn thành phần thực hành!")).toBeVisible();
    const done = (await progress(page)).done as string[];
    for (const key of [1, 2, 3, 4].map((n) => `basic-05/practice-${n}`))
      expect(done, key).toContain(key);
    expect(done).toContain("basic-05/practice");
    // Reopened, the practice knows it is done.
    await page.reload();
    await expect(page.getByText("Hoàn thành phần thực hành!")).toBeVisible();
  },
);
