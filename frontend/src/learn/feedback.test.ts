import { describe, expect, it } from "vitest";
import type { CheckResult } from "../api";
import { feedbackFor } from "./feedback";

const base: CheckResult = {
  correct: false,
  columns: { expected: ["order_id", "status"], got: ["order_id", "status"] },
  missing: { count: 0, rows: [] },
  extra: { count: 0, rows: [] },
  order_ok: null,
  expected_rows: 2,
  got_rows: 2,
};

describe("feedback on a checked answer", () => {
  it("says correct with the row count, or that no rows were expected", () => {
    expect(feedbackFor({ ...base, correct: true }).lines).toEqual([
      "Câu lệnh trả về đúng 2 dòng cần có.",
    ]);
    const empty = feedbackFor({
      ...base,
      correct: true,
      expected_rows: 0,
      got_rows: 0,
    });
    expect(empty.lines[0]).toMatch(/không trả về dòng nào, đúng như yêu cầu/);
  });

  it("names the columns when their number differs", () => {
    const f = feedbackFor({
      ...base,
      columns: { expected: ["order_id", "status"], got: ["order_id"] },
      missing: null,
      extra: null,
    });
    expect(f.title).toBe("Khác số cột");
    expect(f.lines[0]).toBe(
      "Câu lệnh của bạn trả về 1 cột (order_id); kết quả cần có 2 cột (order_id, status).",
    );
  });

  it("counts missing and extra rows and shows examples", () => {
    const f = feedbackFor({
      ...base,
      missing: {
        count: 2,
        rows: [
          [1, "Completed"],
          [2, "Cancelled"],
        ],
      },
      extra: { count: 1, rows: [[3, "Cancelled"]] },
      got_rows: 1,
    });
    expect(f.title).toBe("Khác dòng");
    expect(f.lines).toEqual([
      "Thiếu 2 dòng so với kết quả cần có.",
      "Thừa 1 dòng không có trong kết quả cần có.",
    ]);
    expect(f.samples.map((s) => s.rows.length)).toEqual([2, 1]);
  });

  it("says plainly when the answer has no rows", () => {
    const f = feedbackFor({
      ...base,
      missing: { count: 2, rows: [] },
      got_rows: 0,
    });
    expect(f.lines).toEqual(["Câu lệnh không trả về dòng nào; cần có 2 dòng."]);
  });

  it("tells a wrong order from wrong rows", () => {
    const f = feedbackFor({ ...base, order_ok: false });
    expect(f.title).toBe("Sai thứ tự");
    expect(f.lines).toEqual(["Các dòng đã đúng, nhưng chưa đúng thứ tự đề yêu cầu."]);
  });

  it("tells other column names over the same rows", () => {
    const f = feedbackFor({
      ...base,
      columns: { expected: ["order_id", "status"], got: ["id", "status"] },
    });
    expect(f.title).toBe("Khác tên cột");
    expect(f.lines).toEqual([
      "Tên cột: của bạn là id, status; cần là order_id, status.",
      "Các dòng thì đã khớp.",
    ]);
  });
});
