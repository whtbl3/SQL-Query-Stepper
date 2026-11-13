import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { Instructions } from "./Instructions";

const names = new Set(["customers", "name", "customer_id"]);
const codes = (html: string) =>
  [...html.matchAll(/<code>([^<]*)<\/code>/g)].map((m) => m[1].replaceAll("&#x27;", "'"));

describe("the brief's code marks", () => {
  it("marks the exercise's names, quoted values and SQL words in a Vietnamese brief", () => {
    const html = renderToStaticMarkup(
      <Instructions text="Nhiệm vụ: Từ customers lấy name WHERE name = 'Alex'." names={names} />,
    );
    expect(codes(html)).toEqual(["customers", "name", "WHERE", "name", "'Alex'"]);
  });

  it("marks only backticked names in an English brief, so everyday words stay words", () => {
    const html = renderToStaticMarkup(
      <Instructions
        text={
          "Context: A customer says their name.\nTask: From `customers`, keep the customers whose `name` is 'Alex', sorted with ORDER BY."
        }
        names={names}
      />,
    );
    expect(codes(html)).toEqual(["customers", "name", "'Alex'", "ORDER", "BY"]);
    expect(html).toContain("keep the customers whose");
    // A line without backticks in such a brief marks no name either.
    expect(html).toContain("A customer says their name.");
  });
});
