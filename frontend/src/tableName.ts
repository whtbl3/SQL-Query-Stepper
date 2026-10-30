/** Turn a CSV file name into a valid table name: `My Orders.csv` → `my_orders`. */
export function fileToTableName(fileName: string): string {
  const name = fileName
    .replace(/\.[^.]*$/, "")
    .normalize("NFD")
    .replace(/\p{M}/gu, "") // drop accents: "hàng" → "hang"
    .replace(/[đĐ]/g, "d")
    .toLowerCase()
    .replace(/[^a-z0-9_]+/g, "_")
    .replace(/_+/g, "_")
    .replace(/^_|_$/g, "");
  if (!name) return "table";
  return /^[0-9]/.test(name) ? `t_${name}` : name;
}
