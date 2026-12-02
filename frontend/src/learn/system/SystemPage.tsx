import { useContentLang } from "../../content/lang";
import { hrefOf } from "../router";
import { SECTION_TEXT, type SystemSection, itemsOf } from "./sections";
import "./system.css";

/** A System Design page (spec 067). Until its content lands, it says what the page will hold
 *  and that it is coming soon. */
export function SystemPage({ section, item }: { section: SystemSection; item?: string }) {
  const [lang] = useContentLang();
  const about = SECTION_TEXT[section];
  const items = itemsOf(section);
  const current = items.find((i) => i.id === item);
  const soon = lang === "vi" ? "Sắp ra mắt" : "Coming soon";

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
        <span className="sys-soon">{soon}</span>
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
          {items.map((i) => (
            <li key={i.id}>
              <a className="sys-card" href={hrefOf({ name: "system", section, item: i.id })}>
                <strong>{i.label[lang]}</strong>
                <small>{i.detail[lang]}</small>
              </a>
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
