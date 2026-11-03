import { describe, expect, it } from "vitest";
import { SUBJECTS, filterShelf } from "./catalog";

describe("the shelf of subjects", () => {
  it("has SQL's three real courses, and Python and Spark only as planned", () => {
    const sql = SUBJECTS.find((s) => s.id === "sql");
    expect(sql?.planned).toBe(false);
    expect(sql?.courses.map((c) => c.course?.id)).toEqual(["basic", "intermediate", "advanced"]);
    for (const id of ["python", "spark"]) {
      const planned = SUBJECTS.find((s) => s.id === id);
      expect(planned?.planned).toBe(true);
      // A planned subject has no course behind it: nothing to count or to track.
      expect(planned?.courses.every((c) => c.course === undefined)).toBe(true);
    }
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
