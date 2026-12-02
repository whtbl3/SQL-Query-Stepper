import type { ContentLang } from "../../content/lang";
import { type Answer, Rich, type Text, pick } from "./content";
import { UI } from "./strings";

export const LEVEL_CLASS = { Junior: "is-junior", Middle: "is-middle", Senior: "is-senior" };

/** What every answer explains, after its verdict: why, trade-off, and the optional parts. */
export function Notes({ answer: a, lang }: { answer: Answer; lang: ContentLang }) {
  const t = UI[lang];
  const p = (text: Text | undefined) => pick(text, lang);
  return (
    <>
      <section>
        <h4>{t.why}</h4>
        <Rich text={p(a.explain)} />
      </section>
      <section>
        <h4>{t.tradeoff}</h4>
        <Rich text={p(a.tradeoff)} />
      </section>
      {a.changes_when && (
        <section>
          <h4>{t.changes}</h4>
          <Rich text={p(a.changes_when)} />
        </section>
      )}
      {a.follow_up && (
        <section className="sys-follow">
          <h4>{t.follow}</h4>
          <Rich text={p(a.follow_up)} />
        </section>
      )}
      {a.spoken && (
        <details className="sys-spoken">
          <summary>{t.spoken}</summary>
          <Rich text={p(a.spoken)} />
        </details>
      )}
      {a.pitfalls && a.pitfalls.length > 0 && (
        <section>
          <h4>{t.pitfalls}</h4>
          <ul>
            {a.pitfalls.map((pitfall, i) => (
              // biome-ignore lint/suspicious/noArrayIndexKey: fixed text, never reordered
              <li key={i}>
                <Rich text={p(pitfall)} />
              </li>
            ))}
          </ul>
        </section>
      )}
    </>
  );
}
