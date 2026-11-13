import { describe, expect, it } from "vitest";
import { fileExerciseKey, moveExerciseKeys } from "./exerciseKeys";
import { parseProgress } from "./progress";

describe("a file lesson's exercises are kept by ID", () => {
  it("moves a key saved by position to the exercise it was made on", () => {
    // Bài 03-11 kept their order: position N is the N-th exercise now.
    expect(moveExerciseKeys(["basic-04/practice-2"])).toEqual([
      fileExerciseKey("basic-04", "sql-basic-04-ex-02"),
    ]);
  });

  it("follows the order a changed Practice had when the key was saved", () => {
    // INNER JOIN was SQL, matching, SQL, multiple select; its Practice is now the two SQL.
    expect(
      moveExerciseKeys([
        "sql-intermediate-inner-join/practice-1",
        "sql-intermediate-inner-join/practice-2",
        "sql-intermediate-inner-join/practice-3",
        "sql-intermediate-inner-join/practice-4",
      ]),
    ).toEqual([
      "sql-intermediate-inner-join/practice-sql-intermediate-01-ex-01",
      "sql-intermediate-inner-join/practice-sql-intermediate-01-ex-03",
    ]);
    // Only the first two done before: the second SQL exercise is not solved.
    expect(
      moveExerciseKeys([
        "sql-intermediate-inner-join/practice-1",
        "sql-intermediate-inner-join/practice-2",
      ]),
    ).toEqual(["sql-intermediate-inner-join/practice-sql-intermediate-01-ex-01"]);
    // Bài 12 (basic-05): its fifth exercise is now its third.
    expect(moveExerciseKeys(["basic-05/practice-5"])).toEqual([
      "basic-05/practice-sql-basic-12-ex-05",
    ]);
  });

  it("leaves steps, ID keys and legacy units' exercises as they are", () => {
    const keys = [
      "basic-05/practice",
      "basic-05/quiz",
      "basic-05/practice-sql-basic-12-ex-01",
      "advanced-48/practice-1",
    ];
    expect(moveExerciseKeys(keys)).toEqual(keys);
  });

  it("is applied when progress is read", () => {
    const stored = JSON.stringify({
      v: 2,
      done: ["basic-06/practice-1", "basic-06/learn"],
      skipped: [],
      last: null,
    });
    expect(parseProgress(stored).done).toEqual([
      fileExerciseKey("basic-06", "sql-basic-05-ex-01"),
      "basic-06/learn",
    ]);
  });
});
