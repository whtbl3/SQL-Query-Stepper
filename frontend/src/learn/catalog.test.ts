import { describe, expect, it } from "vitest";
import { SUBJECTS, filterShelf } from "./catalog";

describe("the shelf of subjects", () => {
  it("has SQL's and Python's three real courses, and Spark only as planned", () => {
    const sql = SUBJECTS.find((s) => s.id === "sql");
    expect(sql?.planned).toBe(false);
    expect(sql?.courses.map((c) => c.course?.id)).toEqual(["basic", "intermediate", "advanced"]);
    // The Python course (spec 061): Basic, Intermediate and Advanced, at their own levels.
    const python = SUBJECTS.find((s) => s.id === "python");
    expect(python?.planned).toBe(false);
    expect(python?.courses.map((c) => [c.course?.id, c.level, c.title])).toEqual([
      ["python-basic", "basic", "Python Basic"],
      ["python-intermediate", "intermediate", "Python Intermediate"],
      ["python-advanced", "advanced", "Python Advanced"],
    ]);
    const spark = SUBJECTS.find((s) => s.id === "spark");
    expect(spark?.planned).toBe(true);
    // A planned subject has no course behind it: nothing to count or to track.
    expect(spark?.courses.every((c) => c.course === undefined)).toBe(true);
  });

  it("filters by subject and by level, and drops a subject with nothing left", () => {
    expect(filterShelf(SUBJECTS, "all", "all")).toHaveLength(3);
    expect(filterShelf(SUBJECTS, "sql", "all").map((s) => s.id)).toEqual(["sql"]);
    const basic = filterShelf(SUBJECTS, "all", "basic");
    expect(basic.map((s) => s.id)).toEqual(["sql", "python"]);
    expect(basic[0].courses.map((c) => c.level)).toEqual(["basic"]);
    expect(filterShelf(SUBJECTS, "spark", "advanced")).toEqual([]);
  });
});
