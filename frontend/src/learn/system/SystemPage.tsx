import { useState } from "react";
import { type ContentLang, useContentLang } from "../../content/lang";
import { hrefOf } from "../router";
import { Sources } from "./Notes";
import { Question } from "./Question";
import { type Catalog, Rich, type SysItem, type SysNode, pick, useCatalog } from "./content";
import { SECTION_TEXT, type SystemSection, itemsOf } from "./sections";
import "./system.css";

const LEVELS = ["Junior", "Middle", "Senior"] as const;
/** What each level asks of a candidate (owner review, 2026-12-03). */
const LEVEL_TEXT = {
  vi: {
    Junior: "Nhận diện vấn đề và giải pháp",
    Middle: "Triển khai giải pháp và xử lý tình huống lỗi",
    Senior: "Thiết kế dưới ràng buộc, phân tích trade-off, bảo vệ quyết định",
  },
  en: {
    Junior: "Recognise the problem and the solution",
    Middle: "Implement it and handle failure scenarios",
    Senior: "Design under constraints, weigh trade-offs, defend the decision",
  },
};

const words = (lang: ContentLang) =>
  lang === "vi"
    ? { soon: "Sắp ra mắt", right: "câu đúng", overview: "Câu hỏi tổng hợp", scenarios: "câu" }
    : { soon: "Coming soon", right: "right", overview: "Mixed questions", scenarios: "questions" };

/** A System Design page (spec 067). A pattern group shows its overview, its patterns by
 *  subgroup and its mixed questions; a pattern shows its questions by level; anything
 *  without content yet says what it will hold and that it is coming soon. */
export function SystemPage({
  section,
  item,
  sub,
}: {
  section: SystemSection;
  item?: string;
  sub?: string;
}) {
  const [lang] = useContentLang();
  const { catalog } = useCatalog();
  const w = words(lang);
  const about = SECTION_TEXT[section];
  const items = itemsOf(section);
  const current = items.find((i) => i.id === item);
  const nodeOf = (id: string) => catalog?.nodes.find((n) => n.id === `${section}:${id}`);
  const group = current ? nodeOf(current.id) : undefined;
  const pattern = group && sub ? nodeOf(`${current?.id}/${sub}`) : undefined;

  if (catalog && pattern && group)
    return <PatternView catalog={catalog} group={group} node={pattern} />;
  if (catalog && group && current)
    return <GroupView catalog={catalog} section={section} node={group} />;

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
        {(!catalog || current || items.length === 0) && <span className="sys-soon">{w.soon}</span>}
      </h1>
      <p className="sys-lead">{current ? current.detail[lang] : about.lead[lang]}</p>

      {current?.patterns && (
        <ul className="sys-grid">
          {current.patterns.map((name) => (
            <li key={name} className="sys-card is-soon">
              <strong>{name}</strong>
              <small>{w.soon}</small>
            </li>
          ))}
        </ul>
      )}

      {!current && items.length > 0 && (
        <ul className="sys-grid">
          {items.map((i) => {
            const has = nodeOf(i.id);
            const all = has && catalog ? questionsUnder(catalog, has) : [];
            const right = all.filter((q) => catalog?.solved.includes(q.id)).length;
            return (
              <li key={i.id}>
                <a className="sys-card" href={hrefOf({ name: "system", section, item: i.id })}>
                  <strong>{i.label[lang]}</strong>
                  <small>{i.detail[lang]}</small>
                  <span className={`sys-card-foot${has ? " is-live" : ""}`}>
                    {has ? `${right}/${all.length} ${w.right}` : w.soon}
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

/** Every question of a group: its own and its patterns'. */
function questionsUnder(catalog: Catalog, node: SysNode): SysItem[] {
  return catalog.items.filter((q) => q.node === node.id || q.node.startsWith(`${node.id}/`));
}

function useRight(catalog: Catalog) {
  const [right, setRight] = useState<string[]>(() => catalog.solved);
  const add = (id: string) => setRight((list) => (list.includes(id) ? list : [...list, id]));
  return [right, add] as const;
}

function Progress({ done, total, lang }: { done: number; total: number; lang: ContentLang }) {
  return (
    <div className="sys-progress" aria-label={`${done} / ${total}`}>
      <span style={{ width: `${total ? (100 * done) / total : 0}%` }} />
      <small>
        {done}/{total} {words(lang).right}
      </small>
    </div>
  );
}

function GroupView({
  catalog,
  section,
  node,
}: {
  catalog: Catalog;
  section: SystemSection;
  node: SysNode;
}) {
  const [lang] = useContentLang();
  const w = words(lang);
  const [right, addRight] = useRight(catalog);
  const all = questionsUnder(catalog, node);
  const own = catalog.items.filter((q) => q.node === node.id);
  const slug = node.id.split(":")[1];

  return (
    <main className="ui page sys-page">
      <p className="sys-crumbs">
        <span>System Design</span>
        <span aria-hidden="true">/</span>
        <a href={hrefOf({ name: "system", section })}>{SECTION_TEXT[section].label[lang]}</a>
      </p>
      <h1>{pick(node.title, lang)}</h1>
      <p className="sys-lead">{pick(node.summary, lang)}</p>
      <Progress
        done={all.filter((q) => right.includes(q.id)).length}
        total={all.length}
        lang={lang}
      />
      {lang === "en" && !node.reading.en && <p className="sys-note">Vietnamese only for now.</p>}
      <section className="sys-reading">
        <Rich text={pick(node.reading, lang)} />
      </section>

      {node.subgroups?.map((group) => (
        <section key={pick(group.label, lang)} className="sys-subgroup">
          <h2>{pick(group.label, lang)}</h2>
          <ul className="sys-grid">
            {group.items.map((id) => {
              const pattern = catalog.nodes.find((n) => n.id === `${node.id}/${id}`);
              if (!pattern) return null;
              const qs = catalog.items.filter((q) => q.node === pattern.id);
              const done = qs.filter((q) => right.includes(q.id)).length;
              return (
                <li key={id}>
                  <a
                    className="sys-card"
                    href={hrefOf({ name: "system", section, item: slug, sub: id })}
                  >
                    <strong>{pick(pattern.title, lang)}</strong>
                    <small>{pick(pattern.summary, lang)}</small>
                    <span className="sys-card-levels">
                      {LEVELS.map((level) => {
                        const n = qs.filter((q) => q.level === level).length;
                        return (
                          <span key={level} className={n ? `is-${level.toLowerCase()}` : "is-none"}>
                            {level[0]} {n}
                          </span>
                        );
                      })}
                    </span>
                    <span className="sys-card-foot is-live">
                      {done}/{qs.length} {w.right}
                    </span>
                  </a>
                </li>
              );
            })}
          </ul>
        </section>
      ))}

      {own.length > 0 && (
        <>
          <h2 className="sys-qs-title">{w.overview}</h2>
          <ByLevel questions={own} lang={lang} onRight={addRight} />
        </>
      )}
    </main>
  );
}

function PatternView({
  catalog,
  group,
  node,
}: { catalog: Catalog; group: SysNode; node: SysNode }) {
  const [lang] = useContentLang();
  const [right, addRight] = useRight(catalog);
  const qs = catalog.items.filter((q) => q.node === node.id);
  const slug = group.id.split(":")[1];

  return (
    <main className="ui page sys-page">
      <p className="sys-crumbs">
        <span>System Design</span>
        <span aria-hidden="true">/</span>
        <a href={hrefOf({ name: "system", section: "pattern" })}>
          {SECTION_TEXT.pattern.label[lang]}
        </a>
        <span aria-hidden="true">/</span>
        <a href={hrefOf({ name: "system", section: "pattern", item: slug })}>
          {pick(group.title, lang)}
        </a>
      </p>
      <h1>{pick(node.title, lang)}</h1>
      <p className="sys-lead">{pick(node.summary, lang)}</p>
      <Progress
        done={qs.filter((q) => right.includes(q.id)).length}
        total={qs.length}
        lang={lang}
      />
      <section className="sys-reading">
        <Rich text={pick(node.reading, lang)} />
        <Sources sources={node.sources} lang={lang} />
      </section>
      <ByLevel questions={qs} lang={lang} onRight={addRight} showEmpty />
    </main>
  );
}

/** Questions under Junior, Middle and Senior, each level with what it asks of a candidate. */
function ByLevel({
  questions,
  lang,
  onRight,
  showEmpty = false,
}: {
  questions: SysItem[];
  lang: ContentLang;
  onRight: (id: string) => void;
  showEmpty?: boolean;
}) {
  const w = words(lang);
  return (
    <>
      {LEVELS.map((level) => {
        const qs = questions.filter((q) => q.level === level);
        if (qs.length === 0 && !showEmpty) return null;
        return (
          <section key={level} className="sys-level">
            <h3>
              <span className={`sys-q-level is-${level.toLowerCase()}`}>{level}</span>
              {LEVEL_TEXT[lang][level]}
              <small>
                {qs.length} {w.scenarios}
              </small>
            </h3>
            {qs.length === 0 ? (
              <p className="sys-note">{w.soon}</p>
            ) : (
              <div className="sys-qs">
                {qs.map((q, i) => (
                  <Question key={q.id} item={q} index={i} onRight={onRight} />
                ))}
              </div>
            )}
          </section>
        );
      })}
    </>
  );
}
