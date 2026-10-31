import { describe, expect, it } from "vitest";
import type { QueryTable } from "./api";
import { usedAliases } from "./queryTables";

const t = (name: string, alias: string | null, kind: QueryTable["kind"]): QueryTable => ({
  name,
  alias,
  kind,
  columns: [],
});

describe("usedAliases", () => {
  it("lists each loaded table once with its aliases, leaving CTEs out", () => {
    const used = usedAliases([
      t("employees", null, "table"),
      t("employees", "e", "table"),
      t("chain", "c", "cte"),
      t("customers", "a", "table"),
      t("customers", "b", "table"),
    ]);
    expect([...used.entries()]).toEqual([
      ["employees", ["e"]],
      ["customers", ["a", "b"]],
    ]);
  });
});
