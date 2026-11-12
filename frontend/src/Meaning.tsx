import { type CSSProperties, useState } from "react";
import type { Language, NaturalMeaning, QueryMeaning, Step } from "./api";
import { clauseOf, stepKeyword } from "./clause";
import { t } from "./lang";
import { useMedia } from "./theme";

/** Text with `pieces of SQL` in backticks, the pieces shown as code. */
export function Words({ text }: { text: string }) {
  const parts = text.split(/`([^`]*)`/);
  return (
    <>
      {parts.map((part, i) =>
        // Odd parts are the SQL between backticks; the text is fixed, so is its order.
        // biome-ignore lint/suspicious/noArrayIndexKey: see above
        i % 2 ? <code key={i}>{part}</code> : <span key={i}>{part}</span>,
      )}
    </>
  );
}

interface Props {
  meaning: QueryMeaning | null;
  steps: Step[];
  current: number;
  /** The text in the editor is not the one that ran. */
  stale: boolean;
  onSelect: (step: number) => void;
  /** Pointing at a step's sentence (null: none) lights its part of the SQL. */
  onPoint: (step: number | null) => void;
  /** The purpose worded by a model (specs 034, 038), when the server has an API key. */
  natural?: {
    model: string;
    on: boolean;
    onToggle: () => void;
    /** "pending" while the model writes; null when off or not asked yet. */
    result: NaturalMeaning | "pending" | null;
    /** The language the model writes in (spec 035); the rules stay in English. */
    language: Language;
    onLanguage: (language: Language) => void;
  } | null;
}

/** What the query means, in plain words (specs 028, 030): its purpose (or what it
 *  returns), what each CTE holds, then one sentence per step in run order. */
export function Meaning({
  meaning,
  steps,
  current,
  stale,
  onSelect,
  onPoint,
  natural = null,
}: Props) {
  const said = steps.flatMap((step, i) => (step.meaning ? [i] : []));
  const result = natural?.on ? natural.result : null;
  const written = result && result !== "pending" && result.text ? result.text : null;
  const shownNatural = written !== null;
  // On narrow screens the steps' sentences fold away, so the steps come sooner (spec 032).
  const narrow = useMedia("(max-width: 999px)");
  const [unfolded, setUnfolded] = useState(false);
  const listed = !narrow || unfolded;
  if (!meaning && said.length === 0) return null;
  return (
    <section
      className={stale ? "meaning stale" : "meaning"}
      aria-label={t("Ý nghĩa câu lệnh", "What the query means")}
    >
      {/* The head and the purpose stay in view; only the block below them scrolls. */}
      <div className="meaning-top">
        <h2>
          {t("Mục đích", "Purpose")}
          {natural && (
            <button
              type="button"
              className={
                natural.on ? "diagram-toggle natural-toggle on" : "diagram-toggle natural-toggle"
              }
              aria-pressed={natural.on}
              title={t(
                `Để ${natural.model} diễn đạt mục đích tự nhiên hơn (chỉ gửi câu SQL, không bao giờ gửi dữ liệu trong bảng)`,
                `Let ${natural.model} word the purpose more naturally (only the SQL is sent, never the tables' data)`,
              )}
              onClick={natural.onToggle}
            >
              {t("Diễn đạt tự nhiên", "Natural wording")}
            </button>
          )}
          {natural?.on && (
            <fieldset className="natural-language">
              <legend className="visually-hidden">
                {t("Ngôn ngữ của phần diễn đạt", "Language of the wording")}
              </legend>
              {(["en", "vi"] as const).map((language) => (
                <button
                  key={language}
                  type="button"
                  aria-pressed={natural.language === language}
                  title={language === "en" ? "English" : "Tiếng Việt"}
                  onClick={() => natural.onLanguage(language)}
                >
                  {language.toUpperCase()}
                </button>
              ))}
            </fieldset>
          )}
        </h2>
        {stale && (
          <p className="meaning-stale">
            {t(
              "của câu lệnh đã chạy; chạy lại để cập nhật",
              "of the query that ran; run again to update",
            )}
          </p>
        )}
        {meaning && (
          <p
            // A new sentence fades in; while the model writes, the rules' text shimmers.
            key={shownNatural ? "natural" : "rules"}
            className={[
              "meaning-summary",
              shownNatural ? "natural" : "",
              result === "pending" ? "is-writing" : "",
            ]
              .filter(Boolean)
              .join(" ")}
          >
            {/* What the query is for (spec 030), or what it returns for shapes the rules do
              not know; the local model's wording of it when that passed its check. */}
            <Words
              text={shownNatural && written ? written : (meaning.purpose ?? meaning.summary)}
            />
          </p>
        )}
        {natural?.on && meaning && result !== null && (
          <p className={result === "pending" ? "natural-note is-writing" : "natural-note"}>
            {result === "pending"
              ? t(`${natural.model} đang viết mục đích`, `${natural.model} is writing the purpose`)
              : written
                ? t(
                    `Mục đích do ${natural.model} viết, đã đối chiếu với điều kiện của câu lệnh.`,
                    `Purpose written by ${natural.model}, checked against the query's conditions.`,
                  )
                : result.reason === "sign in"
                  ? t(
                      "Đăng nhập để mô hình diễn đạt mục đích; đây là cách diễn đạt theo quy tắc.",
                      "Sign in for the model's wording; this is the rules' wording.",
                    )
                  : t(
                      `Cách diễn đạt theo quy tắc: bản của ${natural.model} ${result.reason ?? "không được dùng"}.`,
                      `The rules' wording: ${natural.model}'s ${result.reason ?? "was not used"}.`,
                    )}
          </p>
        )}
      </div>
      <div className="meaning-scroll">
        {meaning?.parts.map((part) => (
          <p key={part.name} className="meaning-part">
            <code className="meaning-name">{part.name}</code> <Words text={part.text} />
          </p>
        ))}
        {narrow && said.length > 0 && (
          <button
            type="button"
            className="link meaning-fold"
            aria-expanded={unfolded}
            onClick={() => setUnfolded(!unfolded)}
          >
            {unfolded
              ? t("Ẩn các bước", "Hide the steps")
              : t(`Mỗi bước làm gì (${said.length})`, `What each step does (${said.length})`)}
          </button>
        )}
        <ol className="meaning-steps" hidden={!listed}>
          {said.map((i) => (
            <li
              key={i}
              className={i === current ? "current" : undefined}
              style={{ "--clause": `var(${clauseOf(steps[i].kind).colorVar})` } as CSSProperties}
            >
              <button
                type="button"
                onClick={() => onSelect(i)}
                onMouseEnter={() => onPoint(i)}
                onMouseLeave={() => onPoint(null)}
                onFocus={() => onPoint(i)}
                onBlur={() => onPoint(null)}
              >
                <span className="meaning-number">{i + 1}</span>
                <span className="meaning-text">
                  <span className="meaning-keyword">{stepKeyword(steps[i])}</span>{" "}
                  <Words text={steps[i].meaning ?? ""} />
                </span>
              </button>
            </li>
          ))}
        </ol>
      </div>
    </section>
  );
}
