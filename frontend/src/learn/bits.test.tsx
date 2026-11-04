import { renderToString } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { LessonTable, TextBlock } from "./bits";

describe("lesson text (spec 044)", () => {
  it("sets **bold** and `code` inside a paragraph", () => {
    const html = renderToString(<TextBlock text="Ta dùng **SQL** với `SELECT`." />);
    expect(html).toContain("<strong>SQL</strong>");
    expect(html).toContain("<code>SELECT</code>");
    expect(html).not.toContain("**");
  });

  it("makes a list when every line starts with a dash, and a paragraph otherwise", () => {
    const list = renderToString(<TextBlock text={"- **Database** lưu\n- **DBMS** quản lý"} />);
    expect(list).toContain('<ul class="lesson-list">');
    expect(list.match(/<li>/g)).toHaveLength(2);
    const para = renderToString(<TextBlock text={"Một dòng\n- không phải danh sách"} />);
    expect(para).toContain("<p>");
    expect(para).not.toContain("<ul");
  });

  it("sets *italic*, but not a star in code or one standing alone", () => {
    const html = renderToString(<TextBlock text={"Chữ *cấu trúc*, cột (`*`), và 2 * 3 * 4."} />);
    expect(html).toContain("<em>cấu trúc</em>");
    expect(html).toContain("<code>*</code>");
    expect(html).toContain("2 * 3 * 4.");
  });

  it("draws a table written in the text, header first, NULL marked", () => {
    const html = renderToString(
      <LessonTable
        rows={[
          ["phone", "city"],
          ["NULL", "**Huế**"],
        ]}
      />,
    );
    expect(html).toContain('<th scope="col">');
    expect(html).toContain('<td class="is-null">');
    expect(html).toContain("<strong>Huế</strong>");
  });
});
