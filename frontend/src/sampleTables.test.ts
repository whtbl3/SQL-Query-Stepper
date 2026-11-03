import { describe, expect, it } from "vitest";
import { sampleShape } from "./sampleTables";
import samples from "./samples.json";

describe("sampleShape", () => {
  it("reads the columns and counts the rows below the separator", () => {
    const markdown = "| id | name |\n|---|---|\n| 1 | An |\n| 2 | Binh |\n";
    expect(sampleShape(markdown)).toEqual({ columns: ["id", "name"], rows: 2 });
  });

  it("knows every sample table, including the ones for the newer examples", () => {
    const names = samples.tables.map((t) => t.name);
    expect(names).toEqual(expect.arrayContaining(["sales", "customer_rfm"]));
    for (const table of samples.tables) {
      expect(sampleShape(table.markdown).rows).toBeGreaterThan(0);
    }
  });
});
