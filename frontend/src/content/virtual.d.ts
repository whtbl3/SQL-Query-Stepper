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
  /** Each lesson's body, loaded when the lesson opens (empty in unit tests: bodies stay inline). */
  export const bodies: Record<
    string,
    () => Promise<{
      default: {
        blocks: import("./contract").FileLesson["blocks"];
        en: import("./contract").FileLesson["blocks"] | null;
      };
    }>
  >;
  export default index;
}
