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
