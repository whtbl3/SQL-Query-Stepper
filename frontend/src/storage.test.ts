import { describe, expect, it, vi } from "vitest";
import {
  type LoadEntry,
  type Memory,
  currentTables,
  emptyMemory,
  needsRestore,
  recordDelete,
  recordLoad,
  restore,
} from "./storage";

const md = (text: string, tables: string[]): LoadEntry => ({
  kind: "markdown",
  text,
  name: "",
  tables,
});

describe("memory of loaded tables", () => {
  it("remembers loads in order", () => {
    let mem: Memory = emptyMemory();
    mem = recordLoad(mem, md("A", ["customers", "orders"]));
    mem = recordLoad(mem, md("B", ["products"]));
    expect(currentTables(mem)).toEqual(["customers", "orders", "products"]);
  });

  it("a later load of the same name supersedes the earlier one (case-insensitive)", () => {
    let mem = recordLoad(emptyMemory(), md("A", ["customers", "orders"]));
    mem = recordLoad(mem, md("B", ["Orders"]));
    expect(mem.log.map((e) => e.tables)).toEqual([["customers"], ["Orders"]]);
  });

  it("drops entries whose tables are all replaced or deleted", () => {
    let mem = recordLoad(emptyMemory(), md("A", ["t"]));
    mem = recordLoad(mem, md("B", ["t"]));
    expect(mem.log.map((e) => e.text)).toEqual(["B"]);
    mem = recordDelete(mem, "T");
    expect(mem.log).toEqual([]);
  });

  it("needs a restore only when the server lacks a remembered table", () => {
    const mem = recordLoad(emptyMemory(), md("A", ["customers"]));
    expect(needsRestore(mem, ["CUSTOMERS"])).toBe(false);
    expect(needsRestore(mem, [])).toBe(true);
    expect(needsRestore(emptyMemory(), [])).toBe(false);
  });
});

describe("restore", () => {
  it("replays loads in order and deletes tables that were deleted later", async () => {
    let mem = recordLoad(emptyMemory(), md("A", ["customers", "orders"]));
    mem = recordLoad(mem, md("B", ["orders"]));
    mem = recordDelete(mem, "customers");

    const calls: string[] = [];
    const api = {
      load: vi.fn(async (e: LoadEntry) => {
        calls.push(`load ${e.text}`);
        return e.text === "A" ? ["customers", "orders"] : ["orders"];
      }),
      remove: vi.fn(async (name: string) => {
        calls.push(`delete ${name}`);
      }),
    };
    await restore(mem, api);
    expect(calls).toEqual(["load B"]);
  });

  it("replays superseded entries before the newer ones", async () => {
    let mem = recordLoad(emptyMemory(), md("A", ["customers", "orders"]));
    mem = recordLoad(mem, md("B", ["orders"]));
    const calls: string[] = [];
    await restore(mem, {
      load: async (e) => {
        calls.push(`load ${e.text}`);
        return e.text === "A" ? ["customers", "orders"] : ["orders"];
      },
      remove: async (name) => {
        calls.push(`delete ${name}`);
      },
    });
    expect(calls).toEqual(["load A", "load B"]);
  });
});
