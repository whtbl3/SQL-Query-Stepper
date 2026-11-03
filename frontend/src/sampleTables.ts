/** The sample tables (spec 039): what each should look like, to tell when one is missing
 *  or was changed and must be loaded again before an example runs. */

/** A sample table's column names and row count, read from its Markdown. */
export function sampleShape(markdown: string): { columns: string[]; rows: number } {
  const lines = markdown.split("\n").filter((line) => line.trim().startsWith("|"));
  const cells = (line: string) =>
    line
      .trim()
      .replace(/^\||\|$/g, "")
      .split("|")
      .map((c) => c.trim());
  return { columns: lines.length > 0 ? cells(lines[0]) : [], rows: Math.max(lines.length - 2, 0) };
}
