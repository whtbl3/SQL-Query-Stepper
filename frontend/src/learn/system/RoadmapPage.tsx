import { type ContentLang, useContentLang } from "../../content/lang";
import { PageActions } from "../PageActions";
import { hrefOf } from "../router";
import { statsOf } from "./PatternsHome";
import { useCatalog } from "./content";
import { PATTERN_GROUPS, type SystemItem } from "./sections";
import "./overview.css";
import "./roadmap.css";

/** The System Design roadmap (2026-12-05, the owner's pick "B · Sổ hai cột"): every area in
 *  the suggested order, as a ledger. The left column holds the area's number, name and
 *  progress; the right one its pattern families, each with the problem it solves and the names
 *  of its patterns. Nothing is locked. Areas without content yet take one quiet line. */

type Text = { vi: string; en: string };

interface Area {
  no: string;
  name: Text;
  /** Pattern family ids from PATTERN_GROUPS. */
  families: string[];
  /** What an area without content will hold. */
  coming?: Text;
  branch?: boolean;
  /** The area unit (area:<id>) whose page this row opens once it has content. */
  unit?: string;
}

const AREAS: Area[] = [
  {
    no: "01",
    name: { vi: "Nền tảng", en: "Foundations" },
    unit: "foundations",
    families: [],
    coming: { vi: "SQL, Python, Git, Docker, Linux", en: "SQL, Python, Git, Docker, Linux" },
  },
  {
    no: "02",
    name: { vi: "Modeling", en: "Modeling" },
    unit: "modeling",
    families: [],
    coming: { vi: "3NF, dimensional modeling, OLAP", en: "3NF, dimensional modeling, OLAP" },
  },
  { no: "03", name: { vi: "Ingestion", en: "Ingestion" }, families: ["ingestion"] },
  {
    no: "04",
    name: { vi: "Processing", en: "Processing" },
    families: ["idempotency", "data-value"],
  },
  { no: "05", name: { vi: "Orchestration", en: "Orchestration" }, families: ["data-flow"] },
  {
    no: "06a",
    name: { vi: "Batch", en: "Batch" },
    unit: "batch",
    families: [],
    coming: {
      vi: "Spark, Trino, DuckDB, Pandas / Polars",
      en: "Spark, Trino, DuckDB, Pandas / Polars",
    },
    branch: true,
  },
  {
    no: "06b",
    name: { vi: "Streaming", en: "Streaming" },
    families: ["error-management"],
    branch: true,
  },
  { no: "06c", name: { vi: "Lakehouse", en: "Lakehouse" }, families: ["storage"], branch: true },
  {
    no: "07",
    name: { vi: "Quality & Observability", en: "Quality & Observability" },
    families: ["data-quality", "observability"],
  },
  {
    no: "08",
    name: { vi: "Governance & Security", en: "Governance & Security" },
    families: ["security"],
  },
  {
    no: "09",
    name: { vi: "Serving", en: "Serving" },
    unit: "serving",
    families: [],
    coming: { vi: "Semantic layer, BI, reverse ETL", en: "Semantic layer, BI, reverse ETL" },
  },
  {
    no: "10",
    name: { vi: "Platform & Cost", en: "Platform & Cost" },
    unit: "platform",
    families: [],
    coming: { vi: "CI/CD, Terraform, FinOps", en: "CI/CD, Terraform, FinOps" },
  },
  {
    no: "11",
    name: { vi: "Case tổng hợp", en: "Capstone cases" },
    unit: "cases",
    families: [],
    coming: { vi: "case end-to-end có rẽ nhánh", en: "branching end-to-end cases" },
  },
];

const words = (lang: ContentLang) =>
  lang === "vi"
    ? {
        lead: "Thứ tự gợi ý để ôn phỏng vấn Data Engineer, từ nền tảng tới case tổng hợp. Mảng nào cũng mở, học theo thứ tự nào cũng được.",
        right: (d: number, n: number) => (
          <>
            Bạn đã làm đúng <b>{d}</b> trên {n} câu.
          </>
        ),
        next: "Phần dở dang gần nhất là",
        start: "Bắt đầu từ",
        left: (n: number) => `còn ${n} câu`,
        allDone: "Bạn đã làm đúng mọi câu đang có.",
        patterns: (n: number) => `${n} pattern`,
        questions: (d: number, n: number) => `${d}/${n} câu`,
        branch: "Nhánh song song",
        mastered: "Đã nắm",
        soon: (what: string) => `Sắp có. Sẽ gồm ${what}.`,
      }
    : {
        lead: "A suggested order for Data Engineer interview prep, from the foundations to capstone cases. Every area is open; study them in any order.",
        right: (d: number, n: number) => (
          <>
            You have solved <b>{d}</b> of {n} questions.
          </>
        ),
        next: "The nearest unfinished part is",
        start: "Start with",
        left: (n: number) => `${n} to go`,
        allDone: "You have solved every question there is.",
        patterns: (n: number) => `${n} patterns`,
        questions: (d: number, n: number) => `${d}/${n} questions`,
        branch: "Parallel branch",
        mastered: "Mastered",
        soon: (what: string) => `Coming soon: ${what}.`,
      };

const MASTERED = 0.8;
const groupOf = (id: string) => PATTERN_GROUPS.find((g) => g.id === id) as SystemItem;
const familyHref = (id: string) => hrefOf({ name: "system", section: "pattern", item: id });

export function RoadmapPage() {
  const [lang] = useContentLang();
  const w = words(lang);
  const { catalog } = useCatalog();

  const rows = AREAS.map((area) => {
    const fams = area.families
      .map((id) => ({ g: groupOf(id), s: statsOf(catalog, groupOf(id)) }))
      .filter((f) => f.s);
    const questions = fams.reduce((n, f) => n + (f.s?.questions ?? 0), 0);
    const done = fams.reduce((n, f) => n + (f.s?.done ?? 0), 0);
    return { area, fams, questions, done };
  });
  const questions = rows.reduce((n, r) => n + r.questions, 0);
  const done = rows.reduce((n, r) => n + r.done, 0);

  return (
    <main className="ui page sys-page sx-page rm-page">
      <div className="sx-top">
        <PageActions placement="toolbar" />
        <nav className="sx-crumbs" aria-label="Breadcrumb">
          <span>System Design</span>
          <span aria-hidden="true">/</span>
          <span aria-current="page">Roadmap</span>
        </nav>
        <PageActions placement="account" />
      </div>
      <div className="rm-col">
        <header className="px-head rm-head">
          <h1>Roadmap</h1>
          <p>{w.lead}</p>
        </header>
        {catalog && <Where rows={rows} done={done} total={questions} lang={lang} />}
        <ol className="rm-list">
          {rows.map(({ area, fams, questions: q, done: d }) =>
            fams.length === 0 ? (
              <li key={area.no} className="rm-area is-soon">
                <div className="rm-meta">
                  <span className="rm-no">{area.no}</span>
                  <strong>{area.name[lang]}</strong>
                </div>
                {area.unit && catalog?.nodes.some((n) => n.id === `area:${area.unit}`) ? (
                  <p className="rm-soon">
                    <a href={hrefOf({ name: "system", section: "roadmap", item: area.unit })}>
                      {area.coming?.[lang] ?? area.name[lang]} <span aria-hidden="true">→</span>
                    </a>
                  </p>
                ) : (
                  <p className="rm-soon">{area.coming ? w.soon(area.coming[lang]) : null}</p>
                )}
              </li>
            ) : (
              <li key={area.no} className="rm-area">
                <div className="rm-meta">
                  <span className="rm-no">{area.no}</span>
                  <strong>{area.name[lang]}</strong>
                  {area.branch && <span className="rm-branch">{w.branch}</span>}
                  <Meter done={d} total={q} />
                  <span className={`rm-frac${state(d, q)}`}>
                    {q && d / q >= MASTERED ? `${w.mastered} · ` : ""}
                    {d}/{q}
                  </span>
                </div>
                <div className="rm-fams">
                  {fams.map(({ g, s }) => (
                    <a key={g.id} className="rm-fam" href={familyHref(g.id)}>
                      <span className="rm-fam-head">
                        <strong>{g.label[lang]}</strong>
                        <small>
                          {w.patterns(s?.patterns ?? 0)} ·{" "}
                          {w.questions(s?.done ?? 0, s?.questions ?? 0)}
                        </small>
                        <span className="rm-arrow" aria-hidden="true">
                          →
                        </span>
                      </span>
                      <span className="rm-problem">{g.problem?.[lang]}</span>
                      <span className="rm-patterns">
                        {(g.patterns ?? []).map((p) => (
                          <span key={p}>{p}</span>
                        ))}
                      </span>
                    </a>
                  ))}
                </div>
              </li>
            ),
          )}
        </ol>
      </div>
    </main>
  );
}

const state = (done: number, total: number) =>
  total && done / total >= MASTERED ? " is-done" : done ? " is-doing" : "";

function Meter({ done, total }: { done: number; total: number }) {
  return (
    <span className={`rm-meter${state(done, total)}`} aria-hidden="true">
      <span style={{ width: `${total ? (100 * done) / total : 0}%` }} />
    </span>
  );
}

/** One line of where you stand, and the next thing to do: the first family in roadmap order
 *  you have started and not mastered, else the first one you have not started. */
function Where({
  rows,
  done,
  total,
  lang,
}: {
  rows: { fams: { g: SystemItem; s: ReturnType<typeof statsOf> }[] }[];
  done: number;
  total: number;
  lang: ContentLang;
}) {
  const w = words(lang);
  const fams = rows.flatMap((r) => r.fams);
  const open = (f: (typeof fams)[number]) => f.s && f.s.done < f.s.questions * MASTERED;
  const started = fams.find((f) => open(f) && (f.s?.done ?? 0) > 0);
  const fresh = fams.find((f) => (f.s?.done ?? 0) === 0);
  const next = started ?? fresh ?? fams.find(open);
  return (
    <p className="rm-where">
      {w.right(done, total)}{" "}
      {next?.s ? (
        <>
          {started ? w.next : w.start}{" "}
          <a href={familyHref(next.g.id)}>
            {next.g.label[lang]}, {w.left(next.s.questions - next.s.done)}{" "}
            <span className="rm-arrow" aria-hidden="true">
              →
            </span>
          </a>
        </>
      ) : (
        w.allDone
      )}
    </p>
  );
}
