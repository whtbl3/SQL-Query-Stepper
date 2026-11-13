import { renderToString } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { LearnContents, sectionId, sectionsOf } from "./LearnContents";
import type { Block } from "./lesson";

const blocks: Block[] = [
  { heading: "Database" },
  { text: "…" },
  { heading: "DBMS" },
  { sql: "SELECT 1" },
];

describe("a lesson's contents (spec 044)", () => {
  it("lists the Learn step's sections in order, each with its heading's id", () => {
    expect(sectionsOf(blocks)).toEqual([
      { id: "sec-1", title: "Database" },
      { id: "sec-2", title: "DBMS" },
    ]);
    expect(sectionId(blocks, blocks[2] as { heading: string })).toBe("sec-2");
  });

  it("is a rail named Contents with one button per section, none lit before reading", () => {
    const html = renderToString(<LearnContents sections={sectionsOf(blocks)} rail />);
    expect(html).toContain('aria-label="Contents"');
    expect(html.match(/<button/g)).toHaveLength(2);
    expect(html).not.toContain('aria-current="location"');
  });

  it("folds to one button while the Stepper is open, and shows nothing for one section", () => {
    const folded = renderToString(<LearnContents sections={sectionsOf(blocks)} rail={false} />);
    expect(folded).toContain('aria-expanded="false"');
    expect(folded.match(/<button/g)).toHaveLength(1);
    expect(renderToString(<LearnContents sections={sectionsOf(blocks).slice(0, 1)} rail />)).toBe(
      "",
    );
  });
});
