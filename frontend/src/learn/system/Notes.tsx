import { useState } from "react";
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
      <section className="sys-objective">
        <h4>{t.objective}</h4>
        <Rich text={p(a.objective)} />
      </section>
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

/** Graduated hints: one more each time it is asked for, never the whole answer at once. */
export function Hints({ hints, lang }: { hints?: Text[]; lang: ContentLang }) {
  const [shown, setShown] = useState(0);
  if (!hints || hints.length === 0) return null;
  const t = UI[lang];
  return (
    <div className="sys-hints">
      {hints.slice(0, shown).map((hint, i) => (
        <div key={pick(hint, lang)} className="sys-hint">
          <span>{t.nextHint(i + 1, hints.length)}</span>
          <Rich text={pick(hint, lang)} />
        </div>
      ))}
      {shown < hints.length && (
        <button type="button" className="sys-hint-button" onClick={() => setShown(shown + 1)}>
          {shown === 0 ? t.hint : t.nextHint(shown + 1, hints.length)}
        </button>
      )}
    </div>
  );
}

/** The sources a reading's claims were checked against. */
export function Sources({
  sources,
  lang,
}: {
  sources?: { title: string; url: string; note?: string }[];
  lang: ContentLang;
}) {
  if (!sources || sources.length === 0) return null;
  return (
    <section className="sys-sources">
      <h4>{UI[lang].sources}</h4>
      <ul>
        {sources.map((s) => (
          <li key={s.url}>
            <a href={s.url} target="_blank" rel="noreferrer">
              {s.title}{" "}
              <span className="sx-glyph" aria-hidden="true">
                ↗
              </span>
            </a>
            {s.note && <small>{s.note}</small>}
          </li>
        ))}
      </ul>
    </section>
  );
}
