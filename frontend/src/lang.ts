/** The language of the Stepper's own words (labels, sentences, hints).
 *
 *  Vietnamese is the app's language. Home's preview is in English: the screen that holds a
 *  Stepper says which language it speaks with `speak()` at the top of its render, before
 *  its children render, and every sentence is written once in both with `t(vi, en)`. Only
 *  one such screen is mounted at a time (the Sandbox, a lesson's Stepper, or Home's
 *  preview), so one setting for the page is enough. */
export type Lang = "vi" | "en";

let lang: Lang = "vi";

export function speak(next: Lang): void {
  lang = next;
}

export function speaking(): Lang {
  return lang;
}

/** The sentence in the language of the screen being drawn. */
export function t(vi: string, en: string): string {
  return lang === "en" ? en : vi;
}
