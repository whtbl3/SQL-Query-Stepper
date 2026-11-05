import type { Unit } from "./curriculum";

/** A unit finished (review of spec 048): a mark that draws itself the moment the last step is
 *  done, the unit named, and the way on. Opened again later, it is simply there. */
export function UnitComplete({
  unit,
  fresh,
  next,
}: {
  unit: Unit;
  /** Finished just now, on this visit: the mark plays once. */
  fresh: boolean;
  next: { href: string; label: string };
}) {
  return (
    <section className={fresh ? "unit-complete fresh" : "unit-complete"} aria-live="polite">
      <svg className="complete-mark" viewBox="0 0 64 64" aria-hidden="true">
        <circle className="complete-ring" cx="32" cy="32" r="28" pathLength={1} />
        <path className="complete-tick" d="M20 33l8 8 16-18" pathLength={1} />
      </svg>
      <div className="complete-text">
        <h2>Hoàn thành bài {unit.number}</h2>
        <p>
          Bạn đã xong <strong>{unit.title}</strong>
          {unit.steps.length > 1 ? `, cả ${unit.steps.length} bước.` : "."}
        </p>
      </div>
      <a className="btn btn-primary btn-large" href={next.href}>
        {next.label}
      </a>
    </section>
  );
}
