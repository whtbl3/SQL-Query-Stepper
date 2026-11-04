import { Inline } from "./bits";
import { FIGURES, type FigureBlock } from "./lesson";

/** A figure in a lesson's Learn step (spec 044): the drawing, read as its text alternative,
 *  and its caption. A drawing that is missing leaves its place saying so; the lesson goes on. */
export function LessonFigure({
  block,
  figures = FIGURES,
}: { block: FigureBlock; figures?: Record<string, string> }) {
  const svg = figures[block.figure];
  return (
    <figure className={svg ? "lesson-figure" : "lesson-figure is-missing"}>
      {svg ? (
        <div
          className="figure-drawing"
          role="img"
          aria-label={block.alt}
          // The drawings are the lessons' own files, checked by the tests (no script, no
          // handlers, no outside links), and are set inline so the page's tokens colour them.
          // biome-ignore lint/security/noDangerouslySetInnerHtml: trusted, checked lesson files
          dangerouslySetInnerHTML={{ __html: svg }}
        />
      ) : (
        <p className="figure-missing">
          This figure could not be shown. <span className="meta">{block.alt}</span>
        </p>
      )}
      {block.caption && (
        <figcaption>
          <Inline text={block.caption} />
        </figcaption>
      )}
    </figure>
  );
}
