import { describe, expect, it } from "vitest";
import { duckdbText, errorHelp } from "./errorHelp";
import { speak } from "./lang";

// These tests read the Vietnamese half of t(vi, en); the app speaks English (spec 056).
speak("vi");

// The messages are DuckDB's and sqlglot's own, as the API returns them (spec 049).
describe("errors in Vietnamese (spec 049)", () => {
  it("names a column that is not there, with the ones that are", () => {
    const help = errorHelp(
      "duckdb",
      'Binder Error: Referenced column "nam" not found in FROM clause!\nCandidate bindings: "name", "price"',
    );
    expect(help?.title).toBe("Không có cột `nam`");
    expect(help?.lines.join(" ")).toContain("`name`, `price`");
    expect(help?.lesson).toBe("basic-04");
  });

  it("tells a string in double quotes from a column", () => {
    const help = errorHelp(
      "duckdb",
      'Binder Error: Referenced column "New York" not found in FROM clause!',
    );
    expect(help?.lines.join(" ")).toContain("'New York'");
    expect(help?.lesson).toBe("basic-03");
  });

  it("names a table that is not there and the one meant", () => {
    const help = errorHelp(
      "duckdb",
      'Catalog Error: Table with name product does not exist!\nDid you mean "products"?',
    );
    expect(help?.title).toBe("Không có bảng `product`");
    expect(help?.lines.join(" ")).toContain("`products`");
  });

  it("explains GROUP BY, aggregates in WHERE, types and ORDER BY positions", () => {
    expect(
      errorHelp(
        "duckdb",
        'Binder Error: column "product_name" must appear in the GROUP BY clause or must be part of an aggregate function.',
      )?.title,
    ).toBe("Cột `product_name` phải có trong GROUP BY");
    expect(
      errorHelp("duckdb", "Binder Error: WHERE clause cannot contain aggregates!")?.lesson,
    ).toBe("basic-44");
    expect(
      errorHelp("duckdb", "Conversion Error: Could not convert string 'abc' to INT64")?.title,
    ).toBe("Không đổi được 'abc' thành số");
    expect(
      errorHelp(
        "duckdb",
        "Binder Error: Cannot compare values of type VARCHAR and type INTEGER_LITERAL - an explicit cast is required",
      )?.lesson,
    ).toBe("basic-03");
    expect(
      errorHelp("duckdb", "Binder Error: ORDER term out of range - should be between 1 and 4")
        ?.title,
    ).toBe("ORDER BY chỉ tới cột thứ 4");
  });

  it("explains a syntax error, a statement that is not a SELECT, an unknown alias", () => {
    expect(
      errorHelp("parse", "Invalid expression / Unexpected token. Line 1, Col: 40.")?.title,
    ).toBe("Câu lệnh sai cú pháp");
    expect(errorHelp("not_select", "Chỉ xem từng bước được với câu lệnh SELECT.")?.title).toBe(
      "Không phải câu SELECT",
    );
    expect(
      errorHelp(
        "duckdb",
        'Binder Error: Referenced table "p" not found!\nCandidate tables: "products"',
      )?.title,
    ).toBe("Không có bảng hay bí danh `p` trong FROM");
  });

  it("says nothing it does not know, so DuckDB's message stands alone", () => {
    expect(errorHelp("duckdb", "Out of Memory Error: could not allocate block")).toBeNull();
  });

  it("drops the parts of DuckDB's message about the query the Stepper runs inside", () => {
    expect(
      duckdbText(
        "Conversion Error: Could not convert string 'x' to INT64\n\nLINE 1: SELECT * FROM products WHERE price > 'x' ORDER BY __rid NULLS FIRST LIMIT 10001\n    ^^^",
      ),
    ).toBe("Conversion Error: Could not convert string 'x' to INT64");
  });
});
