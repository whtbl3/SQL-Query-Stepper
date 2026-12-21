import { useEffect, useId, useRef, useState } from "react";
import { resolveContent } from "../content/index";
import { sectionTitleIn, unitTitleIn, useContentLang } from "../content/lang";
import { Title } from "./bits";
import { type Course, type Unit, practiceSections } from "./curriculum";
import { unitHref } from "./router";

function searchText(value: string) {
  return value
    .normalize("NFD")
    .replace(/\p{Diacritic}/gu, "")
    .toLowerCase()
    .replaceAll("đ", "d");
}

export function PracticeTopicPicker({ unit, course }: { unit: Unit; course: Course }) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const root = useRef<HTMLDivElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);
  const search = useRef<HTMLInputElement>(null);
  const menuId = useId();
  // Titles in the language lessons are read in (spec 060).
  const [lang] = useContentLang();
  const sections = practiceSections(course)
    .map((section) => ({
      ...section,
      units: section.units.filter((candidate) => {
        const lesson = resolveContent(candidate.id);
        return (
          lesson?.status === "published" &&
          lesson.exercises.length > 0 &&
          searchText(unitTitleIn(candidate, lang)).includes(searchText(query))
        );
      }),
    }))
    .filter((section) => section.units.length > 0);

  useEffect(() => {
    if (!open) return;
    search.current?.focus();
    const outside = (event: PointerEvent) => {
      if (event.target instanceof Node && !root.current?.contains(event.target)) setOpen(false);
    };
    document.addEventListener("pointerdown", outside);
    return () => document.removeEventListener("pointerdown", outside);
  }, [open]);

  return (
    <div
      className="practice-topic-picker"
      ref={root}
      onBlur={(event) => {
        if (
          event.relatedTarget instanceof Node &&
          !event.currentTarget.contains(event.relatedTarget)
        ) {
          setOpen(false);
        }
      }}
      onKeyDown={(event) => {
        if (!open) return;
        if (event.key === "Escape") {
          event.preventDefault();
          event.stopPropagation();
          setOpen(false);
          trigger.current?.focus();
          return;
        }
        const links = Array.from(
          root.current?.querySelectorAll<HTMLAnchorElement>(".practice-topic-option") ?? [],
        );
        const at = links.indexOf(document.activeElement as HTMLAnchorElement);
        if (event.key === "ArrowDown" || (event.key === "ArrowUp" && at >= 0)) {
          event.preventDefault();
          links[(at + (event.key === "ArrowDown" ? 1 : links.length - 1)) % links.length]?.focus();
        }
      }}
    >
      <h1 id="unit-title" aria-label={unitTitleIn(unit, lang)}>
        <button
          type="button"
          className="practice-topic-trigger"
          ref={trigger}
          aria-label="Choose practice topic"
          aria-haspopup="dialog"
          aria-expanded={open}
          aria-controls={menuId}
          onClick={() => {
            setQuery("");
            setOpen(!open);
          }}
        >
          <Title text={unitTitleIn(unit, lang)} />
          <svg viewBox="0 0 20 20" width="18" height="18" fill="none" aria-hidden="true">
            <path d="m5 7 5 5 5-5" stroke="currentColor" strokeWidth="1.5" />
          </svg>
        </button>
      </h1>
      {open && (
        <dialog open id={menuId} className="practice-topic-menu" aria-label="Practice topics">
          <div className="practice-topic-search">
            <svg viewBox="0 0 20 20" width="16" height="16" fill="none" aria-hidden="true">
              <circle cx="8.5" cy="8.5" r="5.5" stroke="currentColor" strokeWidth="1.5" />
              <path d="m13 13 4 4" stroke="currentColor" strokeWidth="1.5" />
            </svg>
            <input
              ref={search}
              type="search"
              aria-label="Search practice topics"
              placeholder="Search topics…"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
            />
          </div>
          <div className="practice-topic-options">
            {sections.map((section) => (
              <section key={section.id} aria-label={sectionTitleIn(section, lang)}>
                <h2>{sectionTitleIn(section, lang)}</h2>
                {section.units.map((candidate) => (
                  <a
                    key={candidate.id}
                    href={unitHref(candidate, "practice")}
                    className="practice-topic-option"
                    aria-current={candidate.id === unit.id ? "page" : undefined}
                    onClick={() => setOpen(false)}
                  >
                    <span>{unitTitleIn(candidate, lang).replaceAll("`", "")}</span>
                    {candidate.id === unit.id && (
                      <svg
                        viewBox="0 0 20 20"
                        width="16"
                        height="16"
                        fill="none"
                        aria-hidden="true"
                      >
                        <path d="m4 10 4 4 8-8" stroke="currentColor" strokeWidth="1.5" />
                      </svg>
                    )}
                  </a>
                ))}
              </section>
            ))}
            {sections.length === 0 && <p className="practice-topic-empty">No topics found.</p>}
          </div>
        </dialog>
      )}
    </div>
  );
}
