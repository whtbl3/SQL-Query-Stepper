import { CompletionContext } from "@codemirror/autocomplete";
import { EditorState } from "@codemirror/state";
import { describe, expect, it } from "vitest";
import { argumentCompletions, callAt } from "./dfCompletions";

const at = (text: string) => {
  const state = EditorState.create({ doc: text });
  return { state, pos: text.length };
};
const labels = (engine: string, text: string) => {
  const { state, pos } = at(text);
  const result = argumentCompletions(engine)(new CompletionContext(state, pos, true));
  return result?.options.map((option) => option.label) ?? null;
};

describe("argument suggestions", () => {
  it("finds the call and the argument being written", () => {
    const { state, pos } = at("users.join(trades, on=F.col('a') == 1, how='le");
    expect(callAt(state, pos)).toMatchObject({ name: "join", owner: "users", index: 2 });
    expect(callAt(at("x = (a + b)").state, 11)).toBeNull();
  });
  it("offers the keyword arguments not given yet", () => {
    expect(labels("pyspark", "users.join(trades, ")).toEqual(["on=", "how="]);
    expect(labels("pyspark", "users.join(trades, on='user_id', h")).toEqual(["how="]);
    expect(labels("pandas", "users.merge(trades, ")).toContain("left_on=");
  });
  it("offers an argument's values inside its quotes", () => {
    expect(labels("pyspark", "users.join(trades, 'user_id', '")).toContain("left_anti");
    expect(labels("pyspark", "users.join(trades, on='user_id', how='")).toContain("left");
    expect(labels("pandas", "df.rank(method='")).toContain("dense");
    expect(labels("pyspark", "F.col('a').cast('")).toContain("double");
  });
  it("leaves column names to the other suggestions", () => {
    expect(labels("pyspark", "users.join(trades, on='")).toBeNull();
  });
});

describe("what a dot is on", () => {
  const tables = [
    { name: "users", columns: [{ name: "user_id", type: "bigint" }] },
    { name: "trades", columns: [{ name: "status", type: "string" }] },
  ];
  const first = async (engine: string, code: string) => {
    const head =
      engine === "pyspark"
        ? "from pyspark.sql import functions as F\n\ndef f(users, trades):\n"
        : "import pandas as pd\n\ndef f(users, trades):\n";
    const doc = head + code;
    const state = EditorState.create({ doc });
    const { dfSuggestions } = await import("./dfCompletions");
    const result = await dfSuggestions(
      engine,
      tables,
      "f",
    )(new CompletionContext(state, doc.length, true));
    return [...(result?.options ?? [])]
      .sort((a, b) => (b.boost ?? 0) - (a.boost ?? 0))
      .slice(0, 4)
      .map((option) => option.label);
  };
  it("reads a variable's value", async () => {
    expect(
      await first(
        "pyspark",
        "    r = (\n        users.join(trades, 'x')  # c\n        .filter(F.col('status') == 'a')\n    )\n    r.",
      ),
    ).toContain("select");
    expect(await first("pyspark", "    g = users.groupBy('city')\n    g.")).toContain("agg");
    expect(await first("pyspark", "    t = F.sum('x')\n    t.")).toContain("alias");
    expect(await first("pyspark", "    w = Window.partitionBy('a')\n    w.")).toContain("orderBy");
    expect(await first("pandas", "    s = users['user_id']\n    s.")).toContain("isin");
    expect(await first("pandas", "    c = users.groupby('a').size()\n    c.")).toContain("isin");
    expect(await first("pandas", "    users.groupby('a')['b'].")).toContain("sum");
    expect(await first("pandas", "    m = users.merge(trades)\n    m.")).toContain("user_id");
  });
});

describe("column names inside quotes", () => {
  const tables = [
    { name: "orders", columns: [{ name: "amount", type: "double" }] },
    { name: "customers", columns: [{ name: "customer_id", type: "bigint" }] },
  ];
  const labelsAfter = async (engine: string, code: string) => {
    const doc = `def f(orders, customers):\n    ${code}`;
    const state = EditorState.create({ doc });
    const { dfSuggestions } = await import("./dfCompletions");
    const result = await dfSuggestions(
      engine,
      tables,
      "f",
    )(new CompletionContext(state, doc.length, true));
    return (result?.options ?? []).map((option) => option.label);
  };

  it("offers this problem's columns in a string argument", async () => {
    expect(await labelsAfter("pyspark", "orders.groupBy('")).toContain("amount");
    expect(await labelsAfter("pyspark", "F.col('")).toContain("customer_id");
    expect(await labelsAfter("pandas", "orders['")).toContain("amount");
  });

  it("does not offer bare column names, which are not Python names", async () => {
    expect(await labelsAfter("pandas", "am")).not.toContain("amount");
  });
});
