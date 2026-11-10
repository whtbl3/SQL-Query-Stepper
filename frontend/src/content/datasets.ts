import schemas from "../../../content/datasets.json";
export const datasets: Record<
  string,
  {
    tables: { name: string; columns: string[] }[];
    relationships: { from: string; to: string; label: string }[];
  }
> = schemas;
