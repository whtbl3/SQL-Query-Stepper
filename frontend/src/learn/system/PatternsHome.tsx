import { type ContentLang, useContentLang } from "../../content/lang";
import { PageActions } from "../PageActions";
import { hrefOf } from "../router";
import { Overview } from "./PatternsOverview";
import { type Catalog, useCatalog } from "./content";
import { PATTERN_GROUPS, type SystemItem } from "./sections";
import "./overview.css";

/** The top of Patterns (2026-12-03, the owner's two-view brief): one header, then either the
 *  Overview, an article that introduces design patterns as a chapter of a technical book, or
 *  the Pattern Library, a compact list of the nine families for those who know the ground. */

export const words = (lang: ContentLang) =>
  lang === "vi"
    ? {
        title: "Data Engineering Design Patterns",
        lead: "Lời giải đã được kiểm chứng cho những vấn đề lặp đi lặp lại trong hệ thống dữ liệu.",
        overview: "Tổng quan",
        library: "Thư viện pattern",
        onPage: "Trên trang này",
        families: (n: number) => `${n} nhóm pattern`,
        questions: (n: number) => `${n} câu hỏi`,
        patterns: (n: number) => `${n} pattern`,
        solved: (d: number, n: number) => `${d} / ${n} đã đúng`,
        open: "Đang mở",
        planned: "Sắp có",
        explore: "Mở thư viện",
        libraryHint: "Đã nắm nền tảng? Vào thẳng nhóm pattern cần luyện.",
        viOnly: "",
        colFamily: "Nhóm pattern",
        colPatterns: "Pattern",
        colQuestions: "Câu hỏi",
        colProgress: "Tiến độ",
        colStatus: "Trạng thái",
      }
    : {
        title: "Data Engineering Design Patterns",
        lead: "Proven solutions to the problems data systems keep running into.",
        overview: "Overview",
        library: "Pattern Library",
        onPage: "On this page",
        families: (n: number) => `${n} pattern families`,
        questions: (n: number) => `${n} questions`,
        patterns: (n: number) => `${n} patterns`,
        solved: (d: number, n: number) => `${d} / ${n} solved`,
        open: "Available",
        planned: "Planned",
        explore: "Open the library",
        libraryHint: "Know the ground? Go straight to the family you want to practise.",
        viOnly: "This introduction is written in Vietnamese first; the English version is coming.",
        colFamily: "Pattern family",
        colPatterns: "Patterns",
        colQuestions: "Questions",
        colProgress: "Progress",
        colStatus: "Status",
      };

/** What the catalog holds for a family: its published patterns, questions and solved ones. */
export function statsOf(catalog: Catalog | null, group: SystemItem) {
  const id = group.catalogId ?? `pattern:${group.id}`;
  const node = catalog?.nodes.find((n) => n.id === id);
  if (!catalog || !node) return null;
  const patterns =
    catalog.nodes.filter((n) => n.id.startsWith(`${id}/`)).length || (node.topics?.length ?? 0);
  const qs = catalog.items.filter((q) => q.node === id || q.node.startsWith(`${id}/`));
  const done = qs.filter((q) => catalog.solved.includes(q.id)).length;
  return {
    patterns,
    questions: qs.length,
    done,
    isTopics: Boolean(!catalog.nodes.some((n) => n.id.startsWith(`${id}/`)) && node.topics?.length),
  };
}

export function PatternsHome({ view }: { view: "overview" | "library" }) {
  const [lang] = useContentLang();
  const w = words(lang);
  const { catalog } = useCatalog();
  const home = hrefOf({ name: "system", section: "pattern" });
  const library = hrefOf({ name: "system", section: "pattern", item: "library" });
  return (
    <main className="ui page sys-page sx-page px-page">
      <div className="sx-top">
        <PageActions placement="toolbar" />
        <nav className="sx-crumbs" aria-label="Breadcrumb">
          <span>System Design</span>
          <span aria-hidden="true">/</span>
          <span aria-current="page">Patterns &amp; Principles</span>
        </nav>
        <PageActions placement="account" />
      </div>
      <header className="px-head">
        <h1>{w.title}</h1>
        <p>{w.lead}</p>
      </header>
      <nav className="sx-tabs px-tabs">
        <a href={home} aria-current={view === "overview" ? "page" : undefined}>
          {w.overview}
        </a>
        <a href={library} aria-current={view === "library" ? "page" : undefined}>
          {w.library}
          <span>{PATTERN_GROUPS.length}</span>
        </a>
      </nav>
      {view === "library" ? (
        <Library catalog={catalog} lang={lang} />
      ) : (
        <Overview lang={lang} libraryHref={library} />
      )}
    </main>
  );
}

/** The nine families as rows: what each solves, what is published, how far you are. */
function Library({ catalog, lang }: { catalog: Catalog | null; lang: ContentLang }) {
  const w = words(lang);
  const all = PATTERN_GROUPS.map((g) => ({ g, s: statsOf(catalog, g) }));
  const questions = all.reduce((n, x) => n + (x.s?.questions ?? 0), 0);
  const done = all.reduce((n, x) => n + (x.s?.done ?? 0), 0);
  return (
    <section className="px-lib" aria-label={w.library}>
      <div className="px-lib-bar">
        <span>
          {w.families(PATTERN_GROUPS.length)} · {w.questions(questions)}
        </span>
        <span>{w.solved(done, questions)}</span>
      </div>
      <div className="px-lib-head" aria-hidden="true">
        <span />
        <span>{w.colFamily}</span>
        <span>{w.colPatterns}</span>
        <span>{w.colQuestions}</span>
        <span>{w.colProgress}</span>
        <span />
      </div>
      <ul>
        {all.map(({ g, s }, i) => (
          <li key={g.id}>
            <a
              href={hrefOf({ name: "system", section: "pattern", item: g.id })}
              className={s ? "is-open" : "is-planned"}
            >
              <span className="px-lib-no">{String(i + 1).padStart(2, "0")}</span>
              <span className="px-lib-name">
                <strong>{g.label[lang]}</strong>
                <small>{g.problem?.[lang]}</small>
              </span>
              <span className="px-lib-num">
                {s
                  ? s.isTopics
                    ? `${s.patterns} ${lang === "vi" ? "chủ đề" : "topics"}`
                    : w.patterns(s.patterns)
                  : ""}
              </span>
              <span className="px-lib-num">
                {s && s.questions > 0 ? w.questions(s.questions) : ""}
              </span>
              <span className="px-lib-progress">
                {s ? (
                  s.questions > 0 ? (
                    <>
                      <span className="px-bar" aria-hidden="true">
                        <span
                          style={{ width: `${s.questions ? (100 * s.done) / s.questions : 0}%` }}
                        />
                      </span>
                      <span>
                        {s.done}/{s.questions}
                      </span>
                    </>
                  ) : (
                    <span className="px-planned">{w.open}</span>
                  )
                ) : (
                  <span className="px-planned">{w.planned}</span>
                )}
              </span>
              <span className="px-lib-go" aria-hidden="true">
                ›
              </span>
            </a>
          </li>
        ))}
      </ul>
    </section>
  );
}
