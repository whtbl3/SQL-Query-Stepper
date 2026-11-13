/** The language of the Stepper's own words (labels, sentences, hints).
 *
 *  English is the app's language (spec 056). Every sentence is written once in both with
 *  `t(vi, en)`, so Vietnamese can come back: a screen may say which language it speaks with
 *  `speak()` at the top of its render, before its children render. Only one such screen is
 *  mounted at a time, so one setting for the page is enough. */
export type Lang = "vi" | "en";

let lang: Lang = "en";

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
