import { renderToString } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { SqlCode } from "./SqlCode";

describe("SQL in a lesson's text", () => {
  it("is coloured by kind, as in the editor, and keeps every character", () => {
    const html = renderToString(<SqlCode code={"SELECT * FROM departments\nWHERE id = 1;"} />);
    expect(html).toContain('<span class="sx-keyword">SELECT</span>');
    expect(html).toContain('<span class="sx-keyword">WHERE</span>');
    expect(html).toContain('<span class="sx-number">1</span>');
    expect(html.replace(/<[^>]+>/g, "").replace(/&#x27;/g, "'")).toBe(
      "SELECT * FROM departments\nWHERE id = 1;",
    );
  });
});
