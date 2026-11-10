import { afterEach, expect, it, vi } from "vitest";
import { postgresRunner } from "./adapters";

afterEach(() => vi.unstubAllGlobals());
const request = {
  sql: "SELECT name FROM customers",
  datasetId: "sales_orders_v1",
  allowedTables: ["payments"],
  mode: "read_only" as const,
  lessonId: "sql-pilot-select",
  exerciseId: "sql-ex-select",
};
it("sends content IDs instead of treating browser table lists as permission", async () => {
  const fetch = vi.fn().mockResolvedValue({
    ok: true,
    json: async () => ({
      engine: "postgresql",
      columns: ["name"],
      rows: [["Alex"]],
      truncated: false,
    }),
  });
  vi.stubGlobal("fetch", fetch);
  expect((await postgresRunner.execute(request)).engine).toBe("postgresql");
  const [url, options] = fetch.mock.calls[0];
  expect(url).toBe("/api/sql/execute");
  expect(JSON.parse(options.body)).toEqual({
    sql: request.sql,
    dataset_id: "sales_orders_v1",
    lesson_id: "sql-pilot-select",
    exercise_id: "sql-ex-select",
  });
  expect(options.credentials).toBe("same-origin");
});
it("preserves structured database errors and never falls back to fake success", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue({
      ok: false,
      json: async () => ({
        engine: "postgresql",
        columns: [],
        rows: [],
        truncated: false,
        error: { code: "QUERY_TIMEOUT", message: "Timeout" },
      }),
    }),
  );
  expect((await postgresRunner.execute(request)).error?.code).toBe("QUERY_TIMEOUT");
});
it("rejects workspace execution and forwards abort signals", async () => {
  await expect(postgresRunner.execute({ ...request, mode: "isolated_workspace" })).rejects.toThrow(
    "chưa được triển khai",
  );
  const fetch = vi.fn().mockResolvedValue({
    ok: true,
    json: async () => ({ engine: "postgresql", columns: [], rows: [], truncated: false }),
  });
  vi.stubGlobal("fetch", fetch);
  const controller = new AbortController();
  await postgresRunner.execute({ ...request, signal: controller.signal });
  expect(fetch.mock.calls[0][1].signal).toBe(controller.signal);
});
