import { useRef } from "react";
import type { ContentLang } from "../../content/lang";
import { hrefOf } from "../router";
import { LIBRARY_WORDS } from "./LibraryIndex";

const NEW_PROBLEM_WINDOW = 7 * 24 * 60 * 60 * 1000;

export function orderNewProblems<T extends { id: string; published_at?: string }>(items: T[]) {
  const now = Date.now();
  const recent = items
    .filter((item) => {
      const age = now - Date.parse(item.published_at ?? "");
      return age >= 0 && age < NEW_PROBLEM_WINDOW;
    })
    .sort((a, b) => Date.parse(b.published_at ?? "") - Date.parse(a.published_at ?? ""));
  const newIds = new Set(recent.map((item) => item.id));
  return { recent, newIds, ordered: [...recent, ...items.filter((item) => !newIds.has(item.id))] };
}

export function NewProblemNotifications<T extends { id: string; topic: string }>({
  items,
  lang,
  titleOf,
  topicOf,
  onTopic,
}: {
  items: T[];
  lang: ContentLang;
  titleOf: (item: T, lang: ContentLang) => string;
  topicOf: (topic: string, lang: ContentLang) => string;
  onTopic: (topic: string) => void;
}) {
  const popup = useRef<HTMLDetailsElement>(null);
  const label = lang === "vi" ? "Thông báo đề mới" : "New problem notifications";
  return (
    <details
      className="iv-notifications"
      ref={popup}
      onKeyDown={(event) => {
        if (event.key === "Escape" && event.currentTarget.open) {
          event.currentTarget.open = false;
          event.currentTarget.querySelector("summary")?.focus();
        }
      }}
    >
      <summary aria-label={label}>
        <svg
          viewBox="0 0 20 20"
          width="18"
          height="18"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.5"
          strokeLinecap="round"
          strokeLinejoin="round"
          aria-hidden="true"
        >
          <path d="M3.5 14h13l-1.8-2.4V8a4.7 4.7 0 1 0-9.4 0v3.6zM8.3 17a1.8 1.8 0 0 0 3.4 0" />
        </svg>
        {items.length > 0 && <span className="iv-notifications-count">{items.length}</span>}
      </summary>
      <div className="iv-notifications-panel">
        <h2>{label}</h2>
        {items.length ? (
          <ul>
            {items.map((item) => (
              <li key={item.id}>
                <a href={hrefOf({ name: "practice", area: "interviews", item: item.id })}>
                  {titleOf(item, lang)}
                </a>
                <span>
                  {LIBRARY_WORDS[lang].topics}{" "}
                  <button
                    type="button"
                    onClick={() => {
                      if (popup.current) {
                        popup.current.open = false;
                        popup.current.querySelector("summary")?.focus();
                      }
                      onTopic(item.topic);
                    }}
                  >
                    {topicOf(item.topic, lang)}
                  </button>
                </span>
              </li>
            ))}
          </ul>
        ) : (
          <p>
            {lang === "vi"
              ? "Không có đề mới trong 7 ngày qua."
              : "No new problems in the past 7 days."}
          </p>
        )}
      </div>
    </details>
  );
}
