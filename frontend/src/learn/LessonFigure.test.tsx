import { renderToString } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { LessonFigure } from "./LessonFigure";

const svg = '<svg viewBox="0 0 10 10"><text x="1" y="5">Hue</text></svg>';
const block = { figure: "where-null", alt: "Rows kept and dropped", caption: "NULL is dropped." };

describe("a lesson figure (spec 044)", () => {
  it("shows the drawing as one image named by its text alternative, then its caption", () => {
    const html = renderToString(<LessonFigure block={block} figures={{ "where-null": svg }} />);
    expect(html).toContain('role="img"');
    expect(html).toContain('aria-label="Rows kept and dropped"');
    expect(html).toContain("<text");
    expect(html).toMatch(/<figcaption>.*NULL is dropped\..*<\/figcaption>/);
  });

  it("says when its drawing is missing, and still gives its text alternative", () => {
    const html = renderToString(<LessonFigure block={block} figures={{}} />);
    expect(html).toContain("This figure could not be shown.");
    expect(html).toContain("Rows kept and dropped");
    expect(html).not.toContain('role="img"');
  });
});
