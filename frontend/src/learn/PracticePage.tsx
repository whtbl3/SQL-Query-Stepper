import { type ReactNode, useEffect, useRef, useState } from "react";
import { useContentLang } from "../content/lang";
import { FilterSelect } from "./FilterSelect";
import { PracticeHero } from "./PracticeHero";
import data from "./practice-data.json";
import { installReveal } from "./reveal";
import { hrefOf } from "./router";
import "./practice.css";

export type PracticeArea = "modeling" | "interviews";

interface Exercise {
  /** A Data Modeling exercise's page (spec 052); interview cases have none. */
  slug?: string;
  title: string;
  /** English (spec 060), for a modeling card. */
  title_en?: string;
  level: string;
  topic: string;
  tags: string[];
  summary: string;
  summary_en?: string;
  points: string[];
}

const LEVELS = ["Easy", "Medium", "Hard"];
const LEVEL_NAMES: Record<string, string> = { Easy: "Easy", Medium: "Medium", Hard: "Hard" };
const levelName = (level: string) => LEVEL_NAMES[level] ?? level;

/** What each of the two Practice pages says about itself; the exercises are in
 *  practice-data.json. */
const AREAS = {
  modeling: {
    eyebrow: "PRACTICE / DATA MODELING",
    title: "Data modeling.",
    accent: "Right from the grain.",
    lead: "Practice finding the grain, relationships, keys and change history. Model it before you build it.",
    process: [
      "Find the grain and the entities",
      "Design tables and relationships",
      "Check the data's constraints",
    ],
    label: "SCHEMA EXERCISES",
    heading: "Exercise library",
    unit: "exercises",
    topicName: "topics",
    search: "Search exercises or topics",
    empty: "No matching exercises.",
    open: "Open",
    index: () => "Schema",
  },
  interviews: {
    eyebrow: "PRACTICE / INTERVIEWS",
    title: "Think it through.",
    accent: "Explain your decisions.",
    lead: "Practice Coding, System Design, Debugging and Data Modeling scenarios. Read the brief, solve it, and check yourself against the criteria.",
    process: ["Clarify the requirements", "Lay out your approach", "Check against the criteria"],
    label: "INTERVIEW PRACTICE",
    heading: "Scenario library",
    unit: "scenarios",
    topicName: "kinds",
    search: "Search scenarios",
    empty: "No matching scenarios.",
    open: "Start",
    index: (e: Exercise) => e.topic,
    dialog: "Interview, self-practice",
  },
} as const;

const two = (n: number) => String(n).padStart(2, "0");

/** A card's tags: a modeling exercise leads with its topic, then two of its own that do not
 *  repeat it; an interview case shows all of its tags. */
function tagsOf(e: Exercise, area: PracticeArea): string[] {
  if (area === "interviews") return e.tags;
  const others = e.tags.filter((tag) => tag.toLowerCase() !== e.topic.toLowerCase());
  return [e.topic, ...others.slice(0, 2)];
}

/** A Practice page (Data Modeling or Interviews): what the area trains, then its exercises
 *  with a topic and a level filter and a search. A card opens its exercise in a dialog. */
export function PracticePage({ area }: { area: PracticeArea }) {
  const about = AREAS[area];
  const exercises: Exercise[] = data[area];
  const topics = [...new Set(exercises.map((e) => e.topic))];
  const [chosenTopics, setTopics] = useState<string[]>([]);
  const [level, setLevel] = useState<string | null>(null);
  const [query, setQuery] = useState("");
  const [opened, setOpened] = useState<number | null>(null);
  const page = useRef<HTMLElement>(null);
  useEffect(() => (page.current ? installReveal(page.current) : undefined), []);
  // A card reads in the language chosen for lessons and exercises (spec 060).
  const [lang] = useContentLang();
  const titleOf = (e: Exercise) => (lang === "en" && e.title_en) || e.title;
  const summaryOf = (e: Exercise) => (lang === "en" && e.summary_en) || e.summary;

  const needle = query.trim().toLowerCase();
  const shown = exercises
    .map((exercise, i) => ({ exercise, i }))
    .filter(
      ({ exercise: e }) =>
        (chosenTopics.length === 0 || chosenTopics.includes(e.topic)) &&
        (level === null || e.level === level) &&
        [e.title, e.title_en, e.topic, e.summary, e.summary_en, ...e.tags]
          .join(" ")
          .toLowerCase()
          .includes(needle),
    );
  const current = opened === null ? null : exercises[opened];

  return (
    <main className="ui page practice" ref={page}>
      <PracticeHero
        title={about.title}
        accent={about.accent}
        lead={about.lead}
        process={about.process}
      />

      <section className="practice-catalog" aria-labelledby="practice-list-title" data-reveal>
        <div className="practice-head">
          <h2 id="practice-list-title">{about.heading}</h2>
          <p className="practice-count" aria-live="polite">
            {shown.length} {about.unit}
          </p>
        </div>
        <div className="practice-filters">
          <FilterSelect
            multiple
            label={about.topicName === "kinds" ? "Kind" : "Topic"}
            options={topics.map((id) => ({ id, label: id }))}
            allLabel={about.topicName === "kinds" ? "All kinds" : "All topics"}
            countWord={about.topicName}
            hint="Pick one or more"
            value={chosenTopics}
            onChange={setTopics}
          />
          <FilterSelect
            label="Difficulty"
            options={LEVELS.map((id) => ({
              id,
              label: levelName(id),
              tag: `exercise-tag level-${id.toLowerCase()}`,
            }))}
            allLabel="All levels"
            countWord="levels"
            value={level}
            onChange={setLevel}
          />
          <label className="practice-search">
            <span className="visually-hidden">{about.search}</span>
            <input
              type="search"
              value={query}
              placeholder={`${about.search}…`}
              onChange={(e) => setQuery(e.target.value)}
            />
          </label>
        </div>
        {shown.length === 0 ? (
          <p className="practice-empty">{about.empty}</p>
        ) : (
          <ul className={`practice-grid ${area}`}>
            {shown.map(({ exercise: e, i }) => (
              <li key={e.title}>
                <Card
                  href={
                    e.slug ? hrefOf({ name: "practice", area: "modeling", item: e.slug }) : null
                  }
                  onOpen={() => setOpened(i)}
                >
                  <span className="practice-card-top">
                    <span className="practice-index">
                      {about.index(e)} {two(i + 1)}
                    </span>
                    {/* The same level tag as the interview library's (2026-11-28). */}
                    <span className={`exercise-tag level-${e.level.toLowerCase()}`}>
                      {levelName(e.level)}
                    </span>
                  </span>
                  <strong>{titleOf(e)}</strong>
                  <span className="practice-summary">{summaryOf(e)}</span>
                  <span className="practice-tags">
                    {tagsOf(e, area).map((tag) => (
                      <span key={tag}>{tag}</span>
                    ))}
                  </span>
                  <span className="practice-open">{about.open}</span>
                </Card>
              </li>
            ))}
          </ul>
        )}
        <p className="practice-note">
          The criteria are for checking yourself; nothing is graded automatically yet.
        </p>
      </section>

      <footer className="datacravio-footer">
        <span>Chalkline.</span>
        <p>Stay curious. Build with data.</p>
        <a href="/sandbox">Open the Sandbox</a>
      </footer>

      {area === "interviews" && (
        <ExerciseDialog
          kind={AREAS.interviews.dialog}
          exercise={current}
          onClose={() => setOpened(null)}
          key={opened ?? "none"}
        >
          {current && opened !== null && <InterviewPad exercise={current} index={opened} />}
        </ExerciseDialog>
      )}
    </main>
  );
}

/** A library card: a Data Modeling exercise links to its page; an interview case opens
 *  over the page. */
function Card({
  href,
  onOpen,
  children,
}: { href: string | null; onOpen: () => void; children: ReactNode }) {
  return href ? (
    <a className="practice-card" href={href}>
      {children}
    </a>
  ) : (
    <button type="button" className="practice-card" onClick={onOpen}>
      {children}
    </button>
  );
}

/** The exercise over the page: a native modal dialog (focus trapped, Esc closes), also
 *  closed by a click on the backdrop. */
function ExerciseDialog({
  kind,
  exercise,
  onClose,
  children,
}: {
  kind: string;
  exercise: Exercise | null;
  onClose: () => void;
  children: React.ReactNode;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const dialog = ref.current;
    if (!dialog) return;
    if (exercise && !dialog.open) dialog.showModal();
    if (!exercise && dialog.open) dialog.close();
  }, [exercise]);
  return (
    <dialog
      ref={ref}
      className="practice-dialog"
      aria-labelledby="practice-dialog-title"
      onClose={onClose}
      onClick={(e) => {
        if (e.target === ref.current) onClose();
      }}
      onKeyDown={(e) => {
        if (e.key === "Escape") onClose();
      }}
    >
      {exercise && (
        <>
          <header>
            <span>{kind}</span>
            <button type="button" aria-label="Close" onClick={onClose}>
              ✕
            </button>
          </header>
          <div className="practice-dialog-body">
            <h2 id="practice-dialog-title">{exercise.title}</h2>
            <p className="lead">{exercise.summary}</p>
            <h3>To clarify</h3>
            <ul className="practice-points">
              {exercise.points.map((point) => (
                <li key={point}>{point}</li>
              ))}
            </ul>
            {children}
          </div>
        </>
      )}
    </dialog>
  );
}

const notesKey = (index: number) => `chalkline_notes_${index}`;

/** Notes written before the rename were kept under the earlier names. */
function readNotes(index: number): string {
  try {
    return (
      localStorage.getItem(notesKey(index)) ??
      localStorage.getItem(`datacravio_notes_${index}`) ??
      localStorage.getItem(`stepwise_notes_${index}`) ??
      ""
    );
  } catch {
    return "";
  }
}

/** An interview case's workspace: the reader's own answer, kept in this browser when
 *  saved, and the case's criteria to tick off for themselves. */
function InterviewPad({ exercise, index }: { exercise: Exercise; index: number }) {
  const [notes, setNotes] = useState(() => readNotes(index));
  const [ticked, setTicked] = useState<Set<string>>(new Set());
  const [saved, setSaved] = useState<"" | "yes" | "failed">("");

  function save() {
    try {
      localStorage.setItem(notesKey(index), notes);
      setSaved("yes");
    } catch {
      setSaved("failed");
    }
  }

  return (
    <section className="interview-pad">
      <label>
        <span>Your approach</span>
        <textarea
          value={notes}
          placeholder="Write your approach, assumptions, design or SQL query…"
          onChange={(e) => {
            setNotes(e.target.value);
            setSaved("");
          }}
        />
      </label>
      <fieldset>
        <legend>Check against the criteria</legend>
        {exercise.points.map((point) => (
          <label key={point}>
            <input
              type="checkbox"
              checked={ticked.has(point)}
              onChange={() => {
                const next = new Set(ticked);
                if (!next.delete(point)) next.add(point);
                setTicked(next);
              }}
            />
            {point}
          </label>
        ))}
        <p className="interview-progress" aria-live="polite">
          {ticked.size} / {exercise.points.length} criteria ticked
        </p>
      </fieldset>
      <div className="interview-actions">
        <button type="button" className="btn btn-primary" onClick={save}>
          Save notes in this browser
        </button>
        <output>
          {saved === "yes" && "Saved in this browser."}
          {saved === "failed" && "This browser would not save it."}
        </output>
      </div>
    </section>
  );
}
