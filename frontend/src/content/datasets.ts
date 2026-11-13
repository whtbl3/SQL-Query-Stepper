import schemas from "../../../content/datasets.json";

export interface DatasetColumn {
  name: string;
  type: string;
  description: string;
  /** English (spec 060). */
  description_en?: string;
  primary_key: boolean;
  foreign_key: boolean;
}
export interface DatasetTable {
  name: string;
  description: string;
  description_en?: string;
  columns: DatasetColumn[];
}
export interface DatasetMetadata {
  display_name: string;
  tables: DatasetTable[];
  relationships: { from: string; to: string; label: string }[];
}
export const datasets = schemas as Record<string, DatasetMetadata>;
