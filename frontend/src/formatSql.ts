import { formatDialect, postgresql } from "sql-formatter";

export function formatSql(source: string) {
  return formatDialect(source, {
    dialect: postgresql,
    keywordCase: "upper",
    tabWidth: 2,
  });
}
