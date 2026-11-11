declare module "virtual:lesson-meta" {
  const meta: Record<
    string,
    {
      file: string;
      legacy?: boolean;
      draft?: boolean;
      minutes?: number;
      learn: number;
      quiz: number;
      practice: number;
      has: ("learn" | "quiz" | "practice")[];
    }
  >;
  export default meta;
}

declare module "virtual:chalkline-content" {
  const index: import("./contract").ContentIndex;
  export default index;
}
