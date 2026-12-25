import { useState } from "react";
import { useContentLang } from "../../content/lang";
import { PageActions } from "../PageActions";
import { useDebouncedValue } from "../useDebouncedValue";
import { COMPARE_CATEGORIES, COMPARE_PAIRS, type CompareCategory } from "./compareData";
import "./compare.css";

const fold = (text: string) =>
  text.toLocaleLowerCase("vi").normalize("NFD").replace(/\p{M}/gu, "").replaceAll("đ", "d");

export default function ComparePage() {
  const [lang] = useContentLang();
  const [category, setCategory] = useState<CompareCategory | "all">("all");
  const [query, setQuery] = useState("");
  const debouncedQuery = useDebouncedValue(query, 150);
  const [openId, setOpenId] = useState<string>(COMPARE_PAIRS[0].id);

  const needle = fold(debouncedQuery.trim());
  const visible = COMPARE_PAIRS.filter((pair) => {
    if (category !== "all" && pair.category !== category) return false;
    if (!needle) return true;
    const hay = fold(
      [
        pair.leftName,
        pair.rightName,
        pair.tagline.vi,
        pair.tagline.en,
        pair.soundbite.vi,
        pair.soundbite.en,
        ...pair.rows.flatMap((r) => [r.criterion.vi, r.left.vi, r.right.vi]),
      ].join(" "),
    );
    return hay.includes(needle);
  });

  return (
    <main className="ui page cmp-page">
      <header className="cmp-top">
        <div className="cmp-title-wrap">
          <p className="cmp-eyebrow">INTERVIEW HUB / COMPARE &amp; TRADE-OFFS</p>
          <h1>{lang === "vi" ? "Compare & Trade-offs" : "Compare & Trade-offs"}</h1>
          <p className="cmp-lead">
            {lang === "vi"
              ? "Bảng so sánh nhanh các cặp công nghệ và kiến trúc hay bị hỏi nhất trước giờ G phỏng vấn Data Engineer — kèm quy tắc chọn và câu chốt 20 giây."
              : "Fast pre-interview comparison sheets for the most frequently asked Data Engineering technology and architecture trade-offs."}
          </p>
        </div>
        <PageActions />
      </header>

      <div className="cmp-controls">
        <fieldset className="cmp-filters">
          <legend className="visually-hidden">
            {lang === "vi" ? "Lọc nhóm so sánh" : "Filter comparison category"}
          </legend>
          {COMPARE_CATEGORIES.map((cat) => (
            <button
              key={cat.id}
              type="button"
              aria-pressed={category === cat.id}
              onClick={() => setCategory(cat.id)}
            >
              {cat.label[lang]}
            </button>
          ))}
        </fieldset>
        <label className="cmp-search">
          <span className="visually-hidden">
            {lang === "vi" ? "Tìm cặp so sánh" : "Search comparisons"}
          </span>
          <input
            type="search"
            value={query}
            placeholder={
              lang === "vi"
                ? "Tìm Kafka, Iceberg, Star Schema…"
                : "Search Kafka, Iceberg, Star Schema…"
            }
            onChange={(e) => setQuery(e.target.value)}
          />
        </label>
      </div>

      <section className="cmp-list" aria-label="Technology and architecture comparisons">
        {visible.length === 0 ? (
          <p className="cmp-empty">
            {lang === "vi" ? "Không tìm thấy cặp so sánh phù hợp." : "No matching comparisons."}
          </p>
        ) : (
          visible.map((pair) => {
            const expanded = openId === pair.id;
            return (
              <article key={pair.id} className={`cmp-card${expanded ? " is-open" : ""}`}>
                <button
                  type="button"
                  className="cmp-card-head"
                  aria-expanded={expanded}
                  onClick={() => setOpenId(expanded ? "" : pair.id)}
                >
                  <div className="cmp-pair-title">
                    <div className="cmp-vs-line">
                      <strong>{pair.leftName}</strong>
                      <span className="cmp-vs">vs</span>
                      <strong>{pair.rightName}</strong>
                    </div>
                    <small>{pair.tagline[lang]}</small>
                  </div>
                  <span className="cmp-chevron" aria-hidden="true">
                    {expanded ? "⌄" : "›"}
                  </span>
                </button>

                {expanded && (
                  <div className="cmp-card-body">
                    <div className="cmp-table-wrap">
                      <table className="cmp-table">
                        <thead>
                          <tr>
                            <th scope="col">{lang === "vi" ? "Tiêu chí" : "Dimension"}</th>
                            <th scope="col">{pair.leftName}</th>
                            <th scope="col">{pair.rightName}</th>
                          </tr>
                        </thead>
                        <tbody>
                          {pair.rows.map((row) => (
                            <tr key={row.criterion.en}>
                              <th scope="row">{row.criterion[lang]}</th>
                              <td>{row.left[lang]}</td>
                              <td>{row.right[lang]}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>

                    <div className="cmp-decisions">
                      <div className="cmp-pick">
                        <h3>
                          {lang === "vi"
                            ? `Khi nào chọn ${pair.leftName}`
                            : `Choose ${pair.leftName} when`}
                        </h3>
                        <p>{pair.chooseLeft[lang]}</p>
                      </div>
                      <div className="cmp-pick">
                        <h3>
                          {lang === "vi"
                            ? `Khi nào chọn ${pair.rightName}`
                            : `Choose ${pair.rightName} when`}
                        </h3>
                        <p>{pair.chooseRight[lang]}</p>
                      </div>
                    </div>

                    <div className="cmp-soundbite">
                      <div>
                        <span className="cmp-soundbite-label">
                          {lang === "vi" ? "Câu chốt khi phỏng vấn" : "Interview Soundbite"}
                        </span>
                        <p>{pair.soundbite[lang]}</p>
                      </div>
                      {pair.relatedHref && pair.relatedLabel && (
                        <a className="btn btn-quiet btn-small" href={pair.relatedHref}>
                          {pair.relatedLabel[lang]} →
                        </a>
                      )}
                    </div>
                  </div>
                )}
              </article>
            );
          })
        )}
      </section>
    </main>
  );
}
