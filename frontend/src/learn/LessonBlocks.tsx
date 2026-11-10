import { sectionId } from "./LearnContents";
import { LessonFigure } from "./LessonFigure";
import { sqlSpans } from "./SqlCode";
import { Inline, LessonTable, TextBlock } from "./bits";
import type { Block } from "./lesson";

/** The author's text as blocks (specs 044, 047): paragraphs, SQL with its stated result,
 *  tables, asides, lines kept as written and figures. Used by Learn, by a quiz's and an
 *  exercise's explanation and by a worked example. `run` opens a query in the Stepper; a
 *  query marked as shown only (not a SELECT, or after the unit changed the data) has no
 *  button. */
export function LessonBlocks({ blocks, run }: { blocks: Block[]; run?: (sql: string) => void }) {
  return (
    <>
      {blocks.map((block, i) => {
        // The blocks are the author's, fixed and in order; the same words may come twice.
        const key = i;
        if ("sql" in block) {
          const runs = run && block.run !== false;
          return (
            <figure key={key} className="sql-block">
              <pre>
                <code>{sqlSpans(block.sql)}</code>
              </pre>
              {(block.caption || runs) && (
                <figcaption>
                  {block.caption && (
                    <span>
                      <Inline text={block.caption} />
                    </span>
                  )}
                  {runs && (
                    <button type="button" className="btn btn-small" onClick={() => run(block.sql)}>
                      Chạy trong Sandbox
                    </button>
                  )}
                </figcaption>
              )}
            </figure>
          );
        }
        if ("heading" in block) {
          return (
            <h2 key={key} id={sectionId(blocks, block)} className="learn-heading">
              <Inline text={block.heading} />
            </h2>
          );
        }
        if ("figure" in block) return <LessonFigure key={key} block={block} />;
        if ("note" in block) {
          return (
            <aside key={key} className="lesson-note">
              {block.note.split("\n\n").map((part) => (
                <TextBlock key={part} text={part} />
              ))}
            </aside>
          );
        }
        if ("table" in block) {
          return (
            <div key={key} className={block.result ? "lesson-result" : undefined}>
              <LessonTable rows={block.table} />
              {block.more ? <p className="table-more">… và {block.more} dòng nữa</p> : null}
            </div>
          );
        }
        if ("plain" in block) {
          return (
            <pre key={key} className="lesson-plain">
              {block.plain}
            </pre>
          );
        }
        return <TextBlock key={key} text={block.text} />;
      })}
    </>
  );
}
