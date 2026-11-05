/** Common DuckDB and parse errors explained in Vietnamese (spec 049): what went wrong, what
 *  to check, and the lesson that teaches it. Only messages it knows get a help; any other
 *  error is shown as DuckDB wrote it, never with a guess. */
export interface ErrorHelp {
  title: string;
  lines: string[];
  /** The unit that teaches what to fix. */
  lesson?: string;
}

const names = (list: string) =>
  [...list.matchAll(/"([^"]+)"/g)].map((m) => `\`${m[1]}\``).join(", ");

const TYPE_WORDS: [RegExp, string][] = [
  [/^(U?(TINY|SMALL|BIG|HUGE)?INT\d*|INTEGER|DOUBLE|FLOAT|DECIMAL.*|REAL|NUMERIC.*)$/i, "số"],
  [/^BOOL(EAN)?$/i, "đúng/sai"],
  [/^DATE$/i, "ngày"],
  [/^TIMESTAMP.*$/i, "ngày giờ"],
];

export function errorHelp(kind: string, message: string): ErrorHelp | null {
  if (kind === "not_select") {
    return {
      title: "Không phải câu SELECT",
      lines: [
        "Ở đây chỉ chạy được câu lệnh SELECT, loại câu lệnh đọc dữ liệu. Các câu INSERT, UPDATE, DELETE, CREATE… được dạy ở khóa Advanced.",
      ],
    };
  }
  if (kind === "unsupported") {
    return { title: "Stepper chưa hỗ trợ câu lệnh này", lines: [message] };
  }
  if (kind === "too_large") return { title: "Bước này quá nhiều dòng", lines: [message] };
  if (kind === "parse" || /Parser Error|syntax error/i.test(message)) {
    const near = message.match(/syntax error at or near "([^"]+)"/);
    return {
      title: "Câu lệnh sai cú pháp",
      lines: [
        near ? `Câu lệnh sai ở gần \`${near[1]}\`.` : "Câu lệnh viết chưa đúng ngữ pháp SQL.",
        "Kiểm tra dấu phẩy giữa các cột, thứ tự các mệnh đề (SELECT … FROM … WHERE …) và từ khóa đã viết đúng chưa. Số thập phân dùng dấu chấm: 1.5, không phải 1,5.",
      ],
      lesson: "basic-04",
    };
  }
  const column = message.match(/Referenced column "([^"]+)" not found/);
  if (column) {
    const name = column[1];
    const candidates = message.match(/Candidate bindings: (.+)/);
    // "New York" in double quotes is read as a column's name (B03).
    if (/\s/.test(name)) {
      return {
        title: `Không có cột \`${name}\``,
        lines: [
          `Nháy kép dành cho tên cột. Nếu bạn định viết một chuỗi, hãy dùng nháy đơn: '${name}'.`,
        ],
        lesson: "basic-03",
      };
    }
    return {
      title: `Không có cột \`${name}\``,
      lines: [
        "Các bảng trong FROM không có cột tên này. Kiểm tra lại chính tả và cột đó thuộc bảng nào.",
        ...(candidates ? [`Các cột gần giống: ${names(candidates[1])}.`] : []),
      ],
      lesson: "basic-04",
    };
  }
  const table = message.match(/Table with name (\S+) does not exist/);
  if (table) {
    const meant = message.match(/Did you mean "([^"]+)"/);
    return {
      title: `Không có bảng \`${table[1]}\``,
      lines: [
        "Không có bảng nào tên như vậy. Kiểm tra lại tên bảng trong FROM hoặc JOIN.",
        ...(meant ? [`Có phải ý bạn là \`${meant[1]}\`?`] : []),
      ],
      lesson: "basic-02",
    };
  }
  const alias = message.match(/Referenced table "([^"]+)" not found/);
  if (alias) {
    const candidates = message.match(/Candidate tables: (.+)/);
    return {
      title: `Không có bảng hay bí danh \`${alias[1]}\` trong FROM`,
      lines: [
        `Tên trước dấu chấm (\`${alias[1]}.cột\`) phải là tên một bảng hoặc bí danh đặt trong FROM.`,
        ...(candidates ? [`Các bảng trong FROM: ${names(candidates[1])}.`] : []),
      ],
      lesson: "basic-04",
    };
  }
  const group = message.match(/column "([^"]+)" must appear in the GROUP BY clause/);
  if (group) {
    return {
      title: `Cột \`${group[1]}\` phải có trong GROUP BY`,
      lines: [
        "Khi có hàm tổng hợp như COUNT hay SUM, mỗi cột trong SELECT phải nằm trong GROUP BY hoặc nằm trong một hàm tổng hợp.",
      ],
      lesson: "basic-41",
    };
  }
  if (/WHERE clause cannot contain aggregates/.test(message)) {
    return {
      title: "WHERE không dùng được hàm tổng hợp",
      lines: [
        "WHERE lọc từng dòng trước khi nhóm, lúc đó chưa có COUNT, SUM… Điều kiện trên hàm tổng hợp viết ở HAVING.",
      ],
      lesson: "basic-44",
    };
  }
  const convert = message.match(/Could not convert string '([^']*)' to (\w+)/);
  if (convert) {
    const word = TYPE_WORDS.find(([re]) => re.test(convert[2]))?.[1] ?? convert[2];
    return {
      title: `Không đổi được '${convert[1]}' thành ${word}`,
      lines: [
        `Một vế của phép so sánh là cột kiểu ${word}, vế kia là chuỗi '${convert[1]}'. Bỏ nháy nếu đó là một số, hoặc kiểm tra lại cột đang so sánh.`,
      ],
      lesson: "basic-03",
    };
  }
  const compare = message.match(/Cannot compare values of type (\w+) and type (\w+)/);
  if (compare) {
    return {
      title: "Không so sánh được hai kiểu dữ liệu khác nhau",
      lines: [
        `Một vế là ${compare[1]}, vế kia là ${compare[2].replace(/_LITERAL$/, "")}. Hai vế của phép so sánh phải cùng kiểu: chuỗi so với chuỗi (trong nháy đơn), số so với số.`,
      ],
      lesson: "basic-03",
    };
  }
  const order = message.match(/ORDER term out of range - should be between \d+ and (\d+)/);
  if (order) {
    return {
      title: `ORDER BY chỉ tới cột thứ ${order[1]}`,
      lines: [
        `Số trong ORDER BY là vị trí của một cột trong SELECT, nên chỉ được từ 1 đến ${order[1]}.`,
      ],
      lesson: "basic-16",
    };
  }
  return null;
}

/** DuckDB's own message without what it says about the query the Stepper wraps the
 *  learner's in (the LINE and the caret under it, which show hidden columns). */
export function duckdbText(message: string): string {
  return message
    .split(/\n\s*\nLINE \d+:/)[0]
    .split("\n")
    .filter((line) => !line.includes("__rid") && !/^\s*\^+\s*$/.test(line))
    .join("\n")
    .trim();
}
