import { describe, expect, it } from "vitest";
import { assertPublicModule, assertPublicSource } from "../../scripts/content-plugin.mjs";

describe("frontend private grading build guards", () => {
  it("rejects private imports, raw imports and filesystem module paths", () => {
    const privateFile = decodeURIComponent(
      new URL("../../../private/grading/sql/pilot.json", import.meta.url).pathname,
    );
    for (const path of [privateFile, `${privateFile}?raw`, `/@fs${privateFile}?import`]) {
      expect(() => assertPublicModule(path)).toThrow("Private grading data");
    }
    const importZip = decodeURIComponent(
      new URL("../../../_imports/chalkline-bai02-content-va-dap-an-review.zip", import.meta.url)
        .pathname,
    );
    expect(() => assertPublicModule(importZip)).toThrow("Private grading data");
    const localFile = decodeURIComponent(
      new URL("../../../.local/sales-orders-postgres/runner.json", import.meta.url).pathname,
    );
    expect(() => assertPublicModule(localFile)).toThrow("local server configuration");
    expect(() =>
      assertPublicModule(`${localFile.replace("runner.json", "reader.pgpass")}?raw`),
    ).toThrow("local server configuration");
    expect(() => assertPublicModule("/public/images/schema.svg")).not.toThrow();
  });
  it("fails artifact generation if private fields or canaries reach assets", () => {
    for (const source of [
      '{"reference_sql":"hidden"}',
      '{correct_option_ids:["x"]}',
      '{correct_option_id:"x"}',
      '{wrong_option_reasons:{x:"hidden"}}',
      "CHALKLINE_PRIVATE_GRADING_NEVER_SHIP_73b91",
    ]) {
      expect(() => assertPublicSource(source, "asset.js")).toThrow("Private answer leakage");
    }
    expect(() =>
      assertPublicSource("SELECT visible_example FROM customers", "asset.js"),
    ).not.toThrow();
  });
});
