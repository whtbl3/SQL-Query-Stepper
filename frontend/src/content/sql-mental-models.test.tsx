import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { joinExampleSql, joinRows } from "./JoinExplorer";
import { LessonRenderer } from "./LessonRenderer";
import { windowFrame } from "./WindowFrameExplorer";
import { resolveContent } from "./index";
import { type ContentLang, localizeLesson } from "./lang";

describe("SQL lesson mental models", () => {
  it("keeps pair multiplicity and pads the correct side for each JOIN", () => {
    const alex = [
      { customerId: 1, name: "Alex", orderId: 101 },
      { customerId: 1, name: "Alex", orderId: 102 },
    ];
    const maya = { customerId: 2, name: "Maya", orderId: null };
    const john = { customerId: 3, name: "John", orderId: 104 };
    const guest = { customerId: null, name: null, orderId: 103 };
    expect(joinRows("INNER")).toEqual([...alex, john]);
    expect(joinRows("LEFT")).toEqual([...alex, maya, john]);
    expect(joinRows("RIGHT")).toEqual([...alex, john, guest]);
    expect(joinRows("FULL")).toEqual([...alex, maya, john, guest]);
  });

  it.each(["INNER", "LEFT", "RIGHT", "FULL"] as const)(
    "makes %s JOIN SQL self-contained with the displayed sample",
    (kind) => {
      const sql = joinExampleSql(kind);
      expect(sql).toContain("WITH customers(customer_id, name) AS (");
      expect(sql).toContain("VALUES (1, 'Alex'), (2, 'Maya'), (3, 'John')");
      expect(sql).toContain("VALUES (101, 1), (102, 1), (103, NULL), (104, 3)");
      expect(sql).toContain(`${kind === "FULL" ? "FULL OUTER" : kind} JOIN orders AS o`);
    },
  );

  it("tracks row positions, same-date peers and independent partitions", () => {
    const orderIds = (mode: Parameters<typeof windowFrame>[0], order: number) =>
      windowFrame(mode, order).map((row) => row.orderId);
    expect(orderIds("rows", 102)).toEqual([101, 102]);
    expect(orderIds("range", 102)).toEqual([101, 102, 103]);
    expect(orderIds("default", 102)).toEqual(orderIds("range", 102));
    expect(orderIds("moving", 104)).toEqual([102, 103, 104]);
    expect(orderIds("partition", 201)).toEqual([201, 202, 203, 204]);
    expect(orderIds("rows", 201)).toEqual([201]);
  });

  it.each(["vi", "en"] as const)(
    "renders both native models through the %s lesson renderer",
    (lang: ContentLang) => {
      const render = (id: string) => {
        const lesson = resolveContent(id);
        if (!lesson) throw new Error(id);
        return renderToStaticMarkup(<LessonRenderer lesson={localizeLesson(lesson, lang)} />);
      };
      for (const [id, count, initialMode] of [
        ["sql-intermediate-inner-join", 3, 0],
        ["sql-intermediate-left-join", 4, 1],
        ["sql-intermediate-right-full-join", 4, 2],
      ] as const) {
        const markup = render(id);
        const visual = markup
          .split('class="sql-model join-explorer"', 2)[1]
          .split("</figure>", 1)[0];
        expect(visual).toContain(`lang="${lang}"`);
        expect(visual).toContain(`<strong>${count}</strong>`);
        expect(visual).toContain(lang === "vi" ? "Sao chép SQL" : "Copy SQL");
        expect(
          visual.match(/type="radio"[^>]+/g)?.findIndex((radio) => radio.includes('checked=""')),
        ).toBe(initialMode);
      }
      const markup = render("sql-intermediate-aggregate-window");
      expect(markup).toContain('class="sql-model window-explorer"');
      expect(markup).toContain("<strong>300</strong>");
      expect(markup).toContain(lang === "vi" ? "Dòng đang xét" : "Current row");
      expect(markup).toContain(lang === "vi" ? "Thứ tự trong OVER" : "Ordering inside OVER");
      expect(markup).toContain("<code>order_date, order_id</code>");
    },
  );
});
