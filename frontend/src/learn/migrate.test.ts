import { describe, expect, it } from "vitest";
import { moveDays, moveKey } from "./migrate";

describe("moving progress to the 01–50 numbering (spec 045)", () => {
  it("moves Basic's lessons and reviews, keeps the rest, drops other reviews", () => {
    expect(moveKey("basic-01/learn")).toEqual(["basic-01/learn"]);
    expect(moveKey("basic-10/quiz")).toEqual(["basic-05/quiz"]);
    expect(moveKey("basic-29/practice")).toEqual(["basic-45/practice"]);
    expect(moveKey("basic-r6/quiz")).toEqual(["basic-46/quiz"]);
    expect(moveKey("basic-r4/practice")).toEqual(["basic-30/practice", "basic-31/practice"]);
    expect(moveKey("intermediate-r2/quiz")).toEqual([]);
    expect(moveKey("intermediate-03/learn")).toEqual(["intermediate-03/learn"]);
  });

  it("moves the day each step was finished with it", () => {
    expect(
      moveDays({
        "basic-09/learn": "2026-11-03",
        "basic-r2/quiz": "2026-11-04",
      }),
    ).toEqual({
      "basic-10/learn": "2026-11-03",
      "basic-11/quiz": "2026-11-04",
    });
  });
});
