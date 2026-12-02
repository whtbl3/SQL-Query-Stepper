import { useState } from "react";
import { useContentLang } from "../../content/lang";
import { hrefOf } from "../router";
import { Question } from "./Question";
import { Rich, type SysNode, pick, useCatalog } from "./content";
import { SECTION_TEXT, type SystemSection, itemsOf } from "./sections";
import "./system.css";

/** A System Design page (spec 067). A pattern group or a tool with content shows its reading
 *  and questions; the rest say what they will hold and that they are coming soon. */
export function SystemPage({ section, item }: { section: SystemSection; item?: string }) {
  const [lang] = useContentLang();
  const { catalog } = useCatalog();
  const about = SECTION_TEXT[section];
  const items = itemsOf(section);
  const current = items.find((i) => i.id === item);
  const soon = lang === "vi" ? "Sắp ra mắt" : "Coming soon";
  const nodeOf = (id: string) => catalog?.nodes.find((n) => n.id === `${section}:${id}`);
  const node = current ? nodeOf(current.id) : undefined;

  if (current && node && catalog) return <NodeView section={section} node={node} />;

  return (
    <main className="ui page sys-page">
      <p className="sys-crumbs">
        <span>System Design</span>
        <span aria-hidden="true">/</span>
        {current ? (
          <a href={hrefOf({ name: "system", section })}>{about.label[lang]}</a>
        ) : (
          <span>{about.label[lang]}</span>
        )}
      </p>
      <h1>
        {current ? current.label[lang] : about.label[lang]}
        {(!catalog || current || items.length === 0) && <span className="sys-soon">{soon}</span>}
      </h1>
      <p className="sys-lead">{current ? current.detail[lang] : about.lead[lang]}</p>

      {current?.patterns && (
        <ul className="sys-grid">
          {current.patterns.map((name) => (
            <li key={name} className="sys-card is-soon">
              <strong>{name}</strong>
              <small>{soon}</small>
            </li>
          ))}
        </ul>
      )}

      {!current && items.length > 0 && (
        <ul className="sys-grid">
          {items.map((i) => {
            const has = nodeOf(i.id);
            const right = has ? has.items.filter((q) => catalog?.solved.includes(q)).length : 0;
            return (
              <li key={i.id}>
                <a className="sys-card" href={hrefOf({ name: "system", section, item: i.id })}>
                  <strong>{i.label[lang]}</strong>
                  <small>{i.detail[lang]}</small>
                  <span className={`sys-card-foot${has ? " is-live" : ""}`}>
                    {has
                      ? `${right}/${has.items.length} ${lang === "vi" ? "câu đúng" : "right"}`
                      : soon}
                  </span>
                </a>
              </li>
            );
          })}
        </ul>
      )}
    </main>
  );
}

function NodeView({ section, node }: { section: SystemSection; node: SysNode }) {
  const [lang] = useContentLang();
  const { catalog } = useCatalog();
  const [right, setRight] = useState<string[]>(() => catalog?.solved ?? []);
  const questions = node.items
    .map((id) => catalog?.items.find((i) => i.id === id))
    .filter((i) => i !== undefined);
  const done = questions.filter((q) => right.includes(q.id)).length;
  const onlyVi = lang === "en" && !node.reading.en;

  return (
    <main className="ui page sys-page">
      <p className="sys-crumbs">
        <span>System Design</span>
        <span aria-hidden="true">/</span>
        <a href={hrefOf({ name: "system", section })}>{SECTION_TEXT[section].label[lang]}</a>
      </p>
      <h1>{pick(node.title, lang)}</h1>
      <p className="sys-lead">{pick(node.summary, lang)}</p>
      <div className="sys-progress" aria-label={`${done} / ${questions.length}`}>
        <span style={{ width: `${questions.length ? (100 * done) / questions.length : 0}%` }} />
        <small>
          {done}/{questions.length} {lang === "vi" ? "câu đúng" : "right"}
        </small>
      </div>
      {onlyVi && <p className="sys-note">Vietnamese only for now.</p>}

      <section className="sys-reading" aria-label={lang === "vi" ? "Bài đọc" : "Reading"}>
        <Rich text={pick(node.reading, lang)} />
      </section>

      <h2 className="sys-qs-title">{lang === "vi" ? "Tình huống" : "Scenarios"}</h2>
      <div className="sys-qs">
        {questions.map((q, i) => (
          <Question
            key={q.id}
            item={q}
            index={i}
            onRight={(id) => setRight((list) => (list.includes(id) ? list : [...list, id]))}
          />
        ))}
      </div>
    </main>
  );
}
