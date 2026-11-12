/** Common DuckDB and parse errors explained in the Stepper's language (spec 049): what went wrong, what
 *  to check, and the lesson that teaches it. Only messages it knows get a help; any other
 *  error is shown as DuckDB wrote it, never with a guess. */
import { t } from "./lang";

export interface ErrorHelp {
  title: string;
  lines: string[];
  /** The unit that teaches what to fix. */
  lesson?: string;
}

const names = (list: string) =>
  [...list.matchAll(/"([^"]+)"/g)].map((m) => `\`${m[1]}\``).join(", ");

// Words chosen when an error is explained, so they follow the language spoken then.
const TYPE_WORDS: [RegExp, () => string][] = [
  [
    /^(U?(TINY|SMALL|BIG|HUGE)?INT\d*|INTEGER|DOUBLE|FLOAT|DECIMAL.*|REAL|NUMERIC.*)$/i,
    () => t("số", "a number"),
  ],
  [/^BOOL(EAN)?$/i, () => t("đúng/sai", "true/false")],
  [/^DATE$/i, () => t("ngày", "a date")],
  [/^TIMESTAMP.*$/i, () => t("ngày giờ", "a timestamp")],
];

export function errorHelp(kind: string, message: string): ErrorHelp | null {
  if (kind === "not_select") {
    return {
      title: t("Không phải câu SELECT", "Not a SELECT query"),
      lines: [
        t(
          "Ở đây chỉ chạy được câu lệnh SELECT, loại câu lệnh đọc dữ liệu. Các câu INSERT, UPDATE, DELETE, CREATE… được dạy ở khóa Advanced.",
          "Only SELECT queries, the kind that read data, run here. INSERT, UPDATE, DELETE, CREATE… are taught in the Advanced course.",
        ),
      ],
    };
  }
  if (kind === "unsupported") {
    return {
      title: t("Stepper chưa hỗ trợ câu lệnh này", "The Stepper does not support this query yet"),
      lines: [message],
    };
  }
  if (kind === "too_large")
    return { title: t("Bước này quá nhiều dòng", "This step has too many rows"), lines: [message] };
  if (kind === "parse" || /Parser Error|syntax error/i.test(message)) {
    const near = message.match(/syntax error at or near "([^"]+)"/);
    return {
      title: t("Câu lệnh sai cú pháp", "Syntax error"),
      lines: [
        near
          ? t(`Câu lệnh sai ở gần \`${near[1]}\`.`, `The query goes wrong near \`${near[1]}\`.`)
          : t("Câu lệnh viết chưa đúng ngữ pháp SQL.", "The query is not valid SQL."),
        t(
          "Kiểm tra dấu phẩy giữa các cột, thứ tự các mệnh đề (SELECT … FROM … WHERE …) và từ khóa đã viết đúng chưa. Số thập phân dùng dấu chấm: 1.5, không phải 1,5.",
          "Check the commas between columns, the order of the clauses (SELECT … FROM … WHERE …) and the spelling of the keywords. Decimals use a dot: 1.5, not 1,5.",
        ),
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
        title: t(`Không có cột \`${name}\``, `No column \`${name}\``),
        lines: [
          t(
            `Nháy kép dành cho tên cột. Nếu bạn định viết một chuỗi, hãy dùng nháy đơn: '${name}'.`,
            `Double quotes are for column names. For a string, use single quotes: '${name}'.`,
          ),
        ],
        lesson: "basic-03",
      };
    }
    return {
      title: t(`Không có cột \`${name}\``, `No column \`${name}\``),
      lines: [
        t(
          "Các bảng trong FROM không có cột tên này. Kiểm tra lại chính tả và cột đó thuộc bảng nào.",
          "No table in FROM has a column with this name. Check the spelling and which table it belongs to.",
        ),
        ...(candidates
          ? [
              t(
                `Các cột gần giống: ${names(candidates[1])}.`,
                `Similar columns: ${names(candidates[1])}.`,
              ),
            ]
          : []),
      ],
      lesson: "basic-04",
    };
  }
  const table = message.match(/Table with name (\S+) does not exist/);
  if (table) {
    const meant = message.match(/Did you mean "([^"]+)"/);
    return {
      title: t(`Không có bảng \`${table[1]}\``, `No table \`${table[1]}\``),
      lines: [
        t(
          "Không có bảng nào tên như vậy. Kiểm tra lại tên bảng trong FROM hoặc JOIN.",
          "There is no table with this name. Check the table names in FROM and JOIN.",
        ),
        ...(meant ? [t(`Có phải ý bạn là \`${meant[1]}\`?`, `Did you mean \`${meant[1]}\`?`)] : []),
      ],
      lesson: "basic-02",
    };
  }
  const alias = message.match(/Referenced table "([^"]+)" not found/);
  if (alias) {
    const candidates = message.match(/Candidate tables: (.+)/);
    return {
      title: t(
        `Không có bảng hay bí danh \`${alias[1]}\` trong FROM`,
        `No table or alias \`${alias[1]}\` in FROM`,
      ),
      lines: [
        t(
          `Tên trước dấu chấm (\`${alias[1]}.cột\`) phải là tên một bảng hoặc bí danh đặt trong FROM.`,
          `The name before the dot (\`${alias[1]}.column\`) must be a table or an alias given in FROM.`,
        ),
        ...(candidates
          ? [
              t(
                `Các bảng trong FROM: ${names(candidates[1])}.`,
                `Tables in FROM: ${names(candidates[1])}.`,
              ),
            ]
          : []),
      ],
      lesson: "basic-04",
    };
  }
  const group = message.match(/column "([^"]+)" must appear in the GROUP BY clause/);
  if (group) {
    return {
      title: t(
        `Cột \`${group[1]}\` phải có trong GROUP BY`,
        `Column \`${group[1]}\` must be in GROUP BY`,
      ),
      lines: [
        t(
          "Khi có hàm tổng hợp như COUNT hay SUM, mỗi cột trong SELECT phải nằm trong GROUP BY hoặc nằm trong một hàm tổng hợp.",
          "With an aggregate such as COUNT or SUM, every column in SELECT must be in GROUP BY or inside an aggregate.",
        ),
      ],
      lesson: "basic-41",
    };
  }
  if (/WHERE clause cannot contain aggregates/.test(message)) {
    return {
      title: t("WHERE không dùng được hàm tổng hợp", "WHERE cannot use aggregates"),
      lines: [
        t(
          "WHERE lọc từng dòng trước khi nhóm, lúc đó chưa có COUNT, SUM… Điều kiện trên hàm tổng hợp viết ở HAVING.",
          "WHERE filters rows before grouping, when there is no COUNT, SUM… yet. A condition on an aggregate goes in HAVING.",
        ),
      ],
      lesson: "basic-44",
    };
  }
  const convert = message.match(/Could not convert string '([^']*)' to (\w+)/);
  if (convert) {
    const word = TYPE_WORDS.find(([re]) => re.test(convert[2]))?.[1]() ?? convert[2];
    return {
      title: t(
        `Không đổi được '${convert[1]}' thành ${word}`,
        `Cannot turn '${convert[1]}' into ${word}`,
      ),
      lines: [
        t(
          `Một vế của phép so sánh là cột kiểu ${word}, vế kia là chuỗi '${convert[1]}'. Bỏ nháy nếu đó là một số, hoặc kiểm tra lại cột đang so sánh.`,
          `One side of the comparison is a column holding ${word}, the other the string '${convert[1]}'. Drop the quotes if it is a number, or check the column being compared.`,
        ),
      ],
      lesson: "basic-03",
    };
  }
  const compare = message.match(/Cannot compare values of type (\w+) and type (\w+)/);
  if (compare) {
    return {
      title: t(
        "Không so sánh được hai kiểu dữ liệu khác nhau",
        "Cannot compare two different data types",
      ),
      lines: [
        t(
          `Một vế là ${compare[1]}, vế kia là ${compare[2].replace(/_LITERAL$/, "")}. Hai vế của phép so sánh phải cùng kiểu: chuỗi so với chuỗi (trong nháy đơn), số so với số.`,
          `One side is ${compare[1]}, the other ${compare[2].replace(/_LITERAL$/, "")}. Both sides must have the same type: string with string (in single quotes), number with number.`,
        ),
      ],
      lesson: "basic-03",
    };
  }
  const order = message.match(/ORDER term out of range - should be between \d+ and (\d+)/);
  if (order) {
    return {
      title: t(
        `ORDER BY chỉ tới cột thứ ${order[1]}`,
        `ORDER BY only goes up to column ${order[1]}`,
      ),
      lines: [
        t(
          `Số trong ORDER BY là vị trí của một cột trong SELECT, nên chỉ được từ 1 đến ${order[1]}.`,
          `A number in ORDER BY is a column's position in SELECT, so it must be from 1 to ${order[1]}.`,
        ),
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
