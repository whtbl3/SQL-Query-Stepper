import { type ReactNode, useEffect, useState } from "react";
import { type ContentLang, useContentLang } from "../../content/lang";
import { PageActions, PageTitleRow } from "../PageActions";
import { type SystemTab, hrefOf } from "../router";
import { Sources } from "./Notes";
import { PatternsHome } from "./PatternsHome";
import { Question } from "./Question";
import { QuestionList } from "./QuestionList";
import {
  type Catalog,
  Rich,
  type SysItem,
  type SysNode,
  anchorOf,
  headingsOf,
  pick,
  useCatalog,
} from "./content";
import { SECTION_TEXT, type SystemSection, itemsOf } from "./sections";
import "./system.css";

const words = (lang: ContentLang) =>
  lang === "vi"
    ? {
        soon: "Sắp ra mắt",
        right: "câu đúng",
        group: "Nhóm pattern",
        pattern: "Pattern",
        progress: "Tiến độ của bạn",
        solved: "đã đúng",
        patterns: "Patterns",
        concepts: "Khái niệm",
        practice: "Luyện tổng hợp",
        cases: "Case thiết kế",
        reference: "Bài đọc",
        questions: "Câu hỏi phỏng vấn",
        allQuestions: "Câu hỏi",
        mixed: "Tổng hợp",
        why: (name: string) => `Vì sao ${name} quan trọng`,
        readOverview: "Đọc tổng quan",
        catalog: "Danh mục pattern",
        nPatterns: (n: number) => `${n} pattern`,
        nQuestions: (n: number) => `${n} câu`,
        apply: "Áp dụng kiến thức",
        mixedHint: "Nhiều pattern cùng lúc, không nói trước cần dùng pattern nào",
        caseHint: "Một hệ thống thật, nhiều quyết định nối nhau",
        minutes: (n: number) => `${n} phút`,
        readTime: (n: number) => `${n} phút đọc`,
        practiceButton: (n: number) => `Luyện tập (${n})`,
        onPage: "Trên trang này",
        related: "Pattern liên quan",
        sources: "Nguồn kiểm chứng",
        interview: "Luyện phỏng vấn",
        questionOf: (i: number, n: number) => `Câu ${String(i).padStart(2, "0")} / ${n}`,
        previous: "Câu trước",
        next: "Câu tiếp",
        backToList: "Về danh sách",
        empty: "Chưa có câu nào ở đây.",
        viOnly: "Hiện mới có tiếng Việt.",
      }
    : {
        soon: "Coming soon",
        right: "right",
        group: "Pattern group",
        pattern: "Pattern",
        progress: "Your progress",
        solved: "solved",
        patterns: "Patterns",
        concepts: "Concepts",
        practice: "Mixed practice",
        cases: "Design cases",
        reference: "Reference",
        questions: "Interview questions",
        allQuestions: "Questions",
        mixed: "Mixed",
        why: (name: string) => `Why ${name.toLowerCase()} matters`,
        readOverview: "Read overview",
        catalog: "Pattern catalog",
        nPatterns: (n: number) => `${n} ${n === 1 ? "pattern" : "patterns"}`,
        nQuestions: (n: number) => `${n} ${n === 1 ? "question" : "questions"}`,
        apply: "Apply your knowledge",
        mixedHint: "Several patterns at once; the pattern is not named in advance",
        caseHint: "A real system, one decision after another",
        minutes: (n: number) => `${n} min`,
        readTime: (n: number) => `${n} min read`,
        practiceButton: (n: number) => `Practice (${n})`,
        onPage: "On this page",
        related: "Related patterns",
        sources: "Sources",
        interview: "Interview practice",
        questionOf: (i: number, n: number) => `Question ${String(i).padStart(2, "0")} / ${n}`,
        previous: "Previous",
        next: "Next question",
        backToList: "Back to the list",
        empty: "No questions here yet.",
        viOnly: "Vietnamese only for now.",
      };

/** "Ghi đè (Overwriting)" → ["Ghi đè", "Overwriting"]. */
function splitLabel(label: string): [string, string | undefined] {
  const m = label.match(/^(.*?)\s*\((.*)\)$/);
  return m ? [m[1], m[2]] : [label, undefined];
}

/** A System Design page (spec 067). A pattern group shows its overview, its patterns by
 *  subgroup and its mixed questions; a pattern shows its questions by level; anything
 *  without content yet says what it will hold and that it is coming soon. */
export function SystemPage({
  section,
  item,
  sub,
  tab,
  q,
}: {
  section: SystemSection;
  item?: string;
  sub?: string;
  tab?: SystemTab;
  q?: string;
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

  // The top of Patterns: the Overview article, or the library at #/system/pattern/library.
  if (section === "pattern" && (!item || item === "library"))
    return <PatternsHome view={item ? "library" : "overview"} />;
  if (catalog && pattern && group)
    return <PatternView catalog={catalog} group={group} node={pattern} tab={tab} q={q} />;
  if (catalog && group && current)
    return <GroupView catalog={catalog} section={section} node={group} tab={tab} q={q} />;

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
      <PageTitleRow>
        <h1>
          {current ? current.label[lang] : about.label[lang]}
          {(!catalog || current || items.length === 0) && (
            <span className="sys-soon">{w.soon}</span>
          )}
        </h1>
      </PageTitleRow>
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

/** "0 / 18 solved" with its bar: a card at the top right of a group. */
function ProgressCard({ done, total, lang }: { done: number; total: number; lang: ContentLang }) {
  const w = words(lang);
  return (
    <div className="sx-progress">
      <span className="sx-eyebrow">{w.progress}</span>
      <p>
        <strong>{done}</strong> / {total} <small>{w.solved}</small>
      </p>
      <span className="sx-progress-bar" aria-hidden="true">
        <span style={{ width: `${total ? (100 * done) / total : 0}%` }} />
      </span>
    </div>
  );
}

function Crumbs({ children }: { children: ReactNode }) {
  return (
    <div className="sx-top">
      <nav className="sx-crumbs" aria-label="Breadcrumb">
        {children}
      </nav>
      <PageActions />
    </div>
  );
}

function Tabs({
  items,
}: { items: { href: string; label: string; count?: number; on: boolean }[] }) {
  return (
    <nav className="sx-tabs">
      {items.map((tab) => (
        <a key={tab.href} href={tab.href} aria-current={tab.on ? "page" : undefined}>
          {tab.label}
          {tab.count !== undefined && <span>{tab.count}</span>}
        </a>
      ))}
    </nav>
  );
}

/** A reading as an engineering-blog article: a measure of ~68 characters, "On this page" and
 *  related patterns fixed on the right (2026-12-03, the owner's Concept 02). */
function Article({
  node,
  lang,
  related,
}: {
  node: SysNode;
  lang: ContentLang;
  related?: { href: string; label: string }[];
}) {
  const w = words(lang);
  const text = pick(node.reading, lang);
  const toc = headingsOf(text);
  const hasSources = Boolean(node.sources?.length);
  return (
    <div className="sx-article-layout">
      <article className="sx-article">
        {lang === "en" && !node.reading.en && <p className="sys-note">{w.viOnly}</p>}
        <Rich text={text} className="sx-prose" />
        {hasSources && (
          <div id={anchorOf("sources")}>
            <Sources sources={node.sources} lang={lang} />
          </div>
        )}
      </article>
      <aside className="sx-aside">
        {(toc.length > 0 || hasSources) && (
          <nav aria-label={w.onPage}>
            <h2 className="sx-eyebrow">{w.onPage}</h2>
            <ul className="sx-toc">
              {toc.map((h) => (
                <li key={h.id}>
                  <a href={`#${h.id}`} onClick={jumpTo(h.id)}>
                    {h.label}
                  </a>
                </li>
              ))}
              {hasSources && (
                <li>
                  <a href={`#${anchorOf("sources")}`} onClick={jumpTo(anchorOf("sources"))}>
                    {w.sources}
                  </a>
                </li>
              )}
            </ul>
          </nav>
        )}
        {related && related.length > 0 && (
          <nav aria-label={w.related}>
            <h2 className="sx-eyebrow">{w.related}</h2>
            <ul className="sx-related">
              {related.map((r) => (
                <li key={r.href}>
                  <a href={r.href}>
                    {r.label}{" "}
                    <span className="sx-glyph" aria-hidden="true">
                      ↗
                    </span>
                  </a>
                </li>
              ))}
            </ul>
          </nav>
        )}
      </aside>
    </div>
  );
}

/** The routes are hash routes, so an in-page anchor scrolls by hand instead of navigating. */
const jumpTo = (id: string) => (event: { preventDefault: () => void }) => {
  event.preventDefault();
  document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" });
};

function GroupView({
  catalog,
  section,
  node,
  tab,
  q,
}: {
  catalog: Catalog;
  section: SystemSection;
  node: SysNode;
  tab?: SystemTab;
  q?: string;
}) {
  const [lang] = useContentLang();
  const w = words(lang);
  const [right, addRight] = useRight(catalog);
  const all = questionsUnder(catalog, node);
  const asked = all.filter((x) => x.kind !== "case");
  const mixed = asked.filter((x) => x.node === node.id);
  const cases = all.filter((x) => x.kind === "case");
  const slug = node.id.split(":")[1];
  const title = pick(node.title, lang);
  const at = (t?: SystemTab, id?: string) =>
    hrefOf({ name: "system", section, item: slug, tab: t, q: id });
  const patterns = catalog.nodes.filter((n) => n.id.startsWith(`${node.id}/`));
  const listTab = tab === "questions" || tab === "practice" || tab === "cases";
  const list = tab === "cases" ? cases : asked;
  // The scope of a question in a group's list: its pattern, or "mixed" for the group's own.
  const scopes = [
    { id: "mixed", label: w.mixed, has: (x: SysItem) => x.node === node.id },
    ...patterns.map((n) => ({
      id: n.id,
      label: pick(n.title, lang),
      has: (x: SysItem) => x.node === n.id,
    })),
  ];

  if (listTab && q)
    return (
      <Workspace
        key={tab}
        back={{ href: at(tab), label: `${title} / ${tab === "cases" ? w.cases : w.allQuestions}` }}
        questions={list}
        current={q}
        hrefOf={(id) => at(tab, id)}
        lang={lang}
        onRight={addRight}
      />
    );

  const [first] = pick(node.reading, lang)
    .replace(/^## .*$/m, "")
    .trim()
    .split(/\n\s*\n/);
  return (
    <main className="ui page sys-page sx-page">
      <Crumbs>
        <span>System Design</span>
        <span aria-hidden="true">/</span>
        <a href={hrefOf({ name: "system", section })}>{SECTION_TEXT[section].label[lang]}</a>
        <span aria-hidden="true">/</span>
        <span aria-current="page">{title}</span>
      </Crumbs>
      <header className="sx-hero">
        <div>
          <p className="sx-eyebrow is-accent">{w.group}</p>
          <h1>{title}</h1>
          <p className="sx-lead">{pick(node.summary, lang)}</p>
        </div>
        <ProgressCard
          done={all.filter((x) => right.includes(x.id)).length}
          total={all.length}
          lang={lang}
        />
      </header>
      <Tabs
        items={[
          { href: at(), label: w.patterns, on: !tab },
          { href: at("concepts"), label: w.concepts, on: tab === "concepts" },
          {
            href: at("questions"),
            label: w.allQuestions,
            count: asked.length,
            on: tab === "questions" || tab === "practice",
          },
          { href: at("cases"), label: w.cases, count: cases.length, on: tab === "cases" },
        ]}
      />

      {tab === "concepts" ? (
        <Article node={node} lang={lang} />
      ) : listTab ? (
        <QuestionList
          key={tab}
          questions={list}
          solved={right}
          lang={lang}
          hrefOf={(id) => at(tab, id)}
          scopes={tab === "cases" ? undefined : scopes}
          initialScope={tab === "practice" ? "mixed" : "all"}
        />
      ) : (
        <>
          <aside className="sx-callout">
            <div>
              <h2>{w.why(title)}</h2>
              <Rich text={first} />
            </div>
            <a href={at("concepts")}>
              {w.readOverview}{" "}
              <span className="sx-glyph" aria-hidden="true">
                ›
              </span>
            </a>
          </aside>

          <div className="sx-section-head">
            <h2>{w.catalog}</h2>
            <span>
              {w.nPatterns(patterns.length)} · {w.nQuestions(all.length)}
            </span>
          </div>
          <div className="sx-catalog">
            {node.subgroups?.map((group, g) => {
              const [name, english] = splitLabel(pick(group.label, lang));
              return (
                <section key={name} className="sx-family">
                  <h3>
                    <span className="sx-family-no">{String(g + 1).padStart(2, "0")}</span>
                    {name}
                    {english && <small>{english}</small>}
                  </h3>
                  <ul>
                    {group.items.map((id) => {
                      const pattern = catalog.nodes.find((n) => n.id === `${node.id}/${id}`);
                      if (!pattern) return null;
                      const qs = catalog.items.filter((x) => x.node === pattern.id);
                      const done = qs.filter((x) => right.includes(x.id)).length;
                      return (
                        <li key={id}>
                          <a href={hrefOf({ name: "system", section, item: slug, sub: id })}>
                            <span className="sx-row-text">
                              <strong>{pick(pattern.title, lang)}</strong>
                              <small>{pick(pattern.summary, lang)}</small>
                            </span>
                            <span
                              className={`sx-row-count${done && done === qs.length ? " is-done" : ""}`}
                            >
                              {done} / {qs.length}
                            </span>
                            <span className="sx-row-go" aria-hidden="true">
                              ›
                            </span>
                          </a>
                        </li>
                      );
                    })}
                  </ul>
                </section>
              );
            })}
          </div>

          <div className="sx-section-head">
            <h2>{w.apply}</h2>
          </div>
          <div className="sx-apply">
            <a href={at("practice")}>
              <span>
                <strong>{w.practice}</strong>
                <small>{w.mixedHint}</small>
              </span>
              <em>
                {w.nQuestions(mixed.length)}{" "}
                <span className="sx-glyph" aria-hidden="true">
                  ›
                </span>
              </em>
            </a>
            <a href={at("cases")} className="is-primary">
              <span>
                <strong>{w.cases}</strong>
                <small>{w.caseHint}</small>
              </span>
              <em>
                {cases.length === 1 ? w.minutes(cases[0].minutes) : w.nQuestions(cases.length)}
                <span className="sx-glyph" aria-hidden="true">
                  ›
                </span>
              </em>
            </a>
          </div>
        </>
      )}
    </main>
  );
}

function PatternView({
  catalog,
  group,
  node,
  tab,
  q,
}: { catalog: Catalog; group: SysNode; node: SysNode; tab?: SystemTab; q?: string }) {
  const [lang] = useContentLang();
  const w = words(lang);
  const [right, addRight] = useRight(catalog);
  const qs = catalog.items.filter((q) => q.node === node.id);
  const slug = group.id.split(":")[1];
  const id = node.id.split("/").pop() ?? "";
  const at = (t?: SystemTab, qid?: string) =>
    hrefOf({ name: "system", section: "pattern", item: slug, sub: id, tab: t, q: qid });
  const groupTitle = pick(group.title, lang);
  const title = pick(node.title, lang);

  if (tab === "questions" && q)
    return (
      <Workspace
        back={{ href: at("questions"), label: `${title} / ${w.questions}` }}
        questions={qs}
        current={q}
        hrefOf={(qid) => at("questions", qid)}
        lang={lang}
        onRight={addRight}
      />
    );
  const nextUp = qs.find((x) => !right.includes(x.id)) ?? qs[0];

  // The family this pattern belongs to names it ("Overwriting pattern"); its siblings come
  // first among the related ones, then the rest of the group.
  const family = group.subgroups?.find((g) => g.items.includes(id));
  const [familyName, familyEnglish] = family ? splitLabel(pick(family.label, lang)) : ["", ""];
  const order = [
    ...(family?.items ?? []),
    ...(group.subgroups?.flatMap((g) => g.items) ?? []),
  ].filter((other, i, list) => other !== id && list.indexOf(other) === i);
  const related = order
    .slice(0, 3)
    .map((other) => catalog.nodes.find((n) => n.id === `${group.id}/${other}`))
    .filter((n): n is SysNode => Boolean(n))
    .map((n) => ({
      href: hrefOf({
        name: "system",
        section: "pattern",
        item: slug,
        sub: n.id.split("/").pop(),
      }),
      label: pick(n.title, lang),
    }));
  const minutes = Math.max(1, Math.round(pick(node.reading, lang).split(/\s+/).length / 220));

  return (
    <main className="ui page sys-page sx-page">
      <Crumbs>
        <span>System Design</span>
        <span aria-hidden="true">/</span>
        <a href={hrefOf({ name: "system", section: "pattern", item: slug })}>{groupTitle}</a>
        <span aria-hidden="true">/</span>
        <span aria-current="page">{title}</span>
      </Crumbs>
      <header className="sx-hero">
        <div>
          <p className="sx-eyebrow is-accent">
            {familyEnglish || familyName ? `${familyEnglish || familyName} · ` : ""}
            {w.pattern}
          </p>
          <h1>{title}</h1>
          <p className="sx-lead">{pick(node.summary, lang)}</p>
          <p className="sx-meta">
            <span className="sx-chip">{groupTitle}</span>
            {familyName && <span className="sx-chip">{familyName}</span>}
            <span>{w.readTime(minutes)}</span>
          </p>
        </div>
        {qs.length > 0 && (
          <a className="sx-cta" href={nextUp ? at("questions", nextUp.id) : at("questions")}>
            {w.practiceButton(qs.length)}{" "}
            <span className="sx-glyph" aria-hidden="true">
              ›
            </span>
          </a>
        )}
      </header>
      <Tabs
        items={[
          { href: at(), label: w.reference, on: tab !== "questions" },
          {
            href: at("questions"),
            label: w.questions,
            count: qs.length,
            on: tab === "questions",
          },
        ]}
      />
      {tab === "questions" ? (
        <QuestionList
          questions={qs}
          solved={right}
          lang={lang}
          hrefOf={(qid) => at("questions", qid)}
        />
      ) : (
        <Article node={node} lang={lang} related={related} />
      )}
    </main>
  );
}

/** Interview practice, one question at a time (2026-12-03, the owner's Concept 03): the
 *  brief on the left, the answer on the right; each question has its own address, so the
 *  list can send you to it and you can come back to it. */
function Workspace({
  back,
  questions,
  current,
  hrefOf: href,
  lang,
  onRight,
}: {
  back: { href: string; label: string };
  questions: SysItem[];
  current: string;
  hrefOf: (id: string) => string;
  lang: ContentLang;
  onRight: (id: string) => void;
}) {
  const w = words(lang);
  const found = questions.findIndex((x) => x.id === current);
  const at = found < 0 ? 0 : found;
  const item = questions[at];
  const prev = questions[at - 1];
  const next = questions[at + 1];
  // biome-ignore lint/correctness/useExhaustiveDependencies: a new question starts at the top.
  useEffect(() => window.scrollTo({ top: 0 }), [item?.id]);
  return (
    <main className="ui page sys-page sx-workspace">
      <div className="sx-ws-top">
        <a className="sx-ws-back" href={back.href}>
          <span className="sx-glyph" aria-hidden="true">
            ‹
          </span>{" "}
          {back.label}
        </a>
        {item && <span className="sx-ws-count">{w.questionOf(at + 1, questions.length)}</span>}
        <PageActions />
      </div>
      {item ? (
        <>
          <Question key={item.id} item={item} index={at} onRight={onRight} layout="workspace" />
          <nav className="sx-ws-nav" aria-label={back.label}>
            {prev ? (
              <a href={href(prev.id)} title={pick(prev.title, lang)}>
                <span className="sx-glyph" aria-hidden="true">
                  ‹
                </span>{" "}
                {w.previous}
              </a>
            ) : (
              <span />
            )}
            <span className="sx-ws-dots" aria-hidden="true">
              {questions.map((x, i) => (
                <i key={x.id} className={i === at ? "is-on" : undefined} />
              ))}
            </span>
            {next ? (
              <a href={href(next.id)} title={pick(next.title, lang)}>
                {w.next}{" "}
                <span className="sx-glyph" aria-hidden="true">
                  ›
                </span>
              </a>
            ) : (
              <a href={back.href}>
                {w.backToList}{" "}
                <span className="sx-glyph" aria-hidden="true">
                  ›
                </span>
              </a>
            )}
          </nav>
        </>
      ) : (
        <p className="sys-note">{w.empty}</p>
      )}
    </main>
  );
}
