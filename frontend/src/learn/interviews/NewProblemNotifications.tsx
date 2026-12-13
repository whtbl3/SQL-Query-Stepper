import { useEffect, useId, useRef, useState } from "react";
import type { ContentLang } from "../../content/lang";
import { hrefOf } from "../router";
import { LIBRARY_WORDS } from "./LibraryIndex";

const NEW_PROBLEM_WINDOW = 7 * 24 * 60 * 60 * 1000;
const READ_AT_KEY = "chalkline.interviews.new-problems-read-at:v1";

function readAtKey(user: string) {
  return `${READ_AT_KEY}:${encodeURIComponent(user.trim().toLowerCase())}`;
}

function storedReadAt(key: string) {
  try {
    const value = Number(localStorage.getItem(key));
    return Number.isFinite(value) ? value : 0;
  } catch {
    return 0;
  }
}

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

export function NewProblemNotifications<
  T extends { id: string; topic: string; published_at?: string },
>({
  items,
  lang,
  user,
  titleOf,
  topicOf,
  onTopic,
}: {
  items: T[];
  lang: ContentLang;
  user: string;
  titleOf: (item: T, lang: ContentLang) => string;
  topicOf: (topic: string, lang: ContentLang) => string;
  onTopic: (topic: string) => void;
}) {
  const popup = useRef<HTMLDetailsElement>(null);
  const panelId = useId();
  const key = readAtKey(user);
  const [readAt, setReadAt] = useState(() => storedReadAt(key));
  const [markedRead, setMarkedRead] = useState(false);
  const label = lang === "vi" ? "Thông báo đề mới" : "New problem notifications";
  const unread = new Set(
    items
      .filter((item) => Date.parse(item.published_at ?? "") > readAt)
      .map((item) => item.id),
  );
  const unreadCount = unread.size;

  useEffect(() => {
    const closeOutside = (event: MouseEvent) => {
      if (popup.current?.open && !popup.current.contains(event.target as Node))
        popup.current.open = false;
    };
    document.addEventListener("click", closeOutside);
    return () => document.removeEventListener("click", closeOutside);
  }, []);

  const markAllRead = () => {
    const next = Date.now();
    setReadAt(next);
    setMarkedRead(true);
    try {
      localStorage.setItem(key, String(next));
    } catch {
      // Keep the read state for this visit if storage is disabled.
    }
  };

  if (items.length === 0) return null;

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
      <summary
        aria-label={
          unreadCount > 0
            ? lang === "vi"
              ? `${label}, ${unreadCount} chưa đọc`
              : `${label}, ${unreadCount} unread`
            : label
        }
        aria-controls={panelId}
      >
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
        {unreadCount > 0 && (
          <span className="iv-notifications-count" aria-hidden="true">
            {unreadCount}
          </span>
        )}
      </summary>
      <div className="iv-notifications-panel" id={panelId} role="region" aria-label={label}>
        <header className="iv-notifications-panel-head">
          <h2>{label}</h2>
          {unreadCount > 0 && (
            <button
              className="iv-notifications-read-all"
              type="button"
              onClick={(event) => {
                event.stopPropagation();
                markAllRead();
              }}
            >
              <svg
                viewBox="0 0 16 16"
                width="14"
                height="14"
                fill="none"
                stroke="currentColor"
                strokeWidth="1.6"
                strokeLinecap="round"
                strokeLinejoin="round"
                aria-hidden="true"
              >
                <path d="m3.2 8.1 2.7 2.7 6.9-6.5" />
              </svg>
              {lang === "vi" ? "Đánh dấu đã đọc" : "Mark all as read"}
            </button>
          )}
          {unreadCount === 0 && markedRead && (
            <span className="iv-notifications-read-status" role="status">
              <svg
                viewBox="0 0 16 16"
                width="14"
                height="14"
                fill="none"
                stroke="currentColor"
                strokeWidth="1.6"
                strokeLinecap="round"
                strokeLinejoin="round"
                aria-hidden="true"
              >
                <path d="m3.2 8.1 2.7 2.7 6.9-6.5" />
              </svg>
              {lang === "vi" ? "Đã đọc hết" : "All caught up"}
            </span>
          )}
        </header>
        <ul>
          {items.map((item) => (
            <li key={item.id} data-unread={unread.has(item.id) ? "" : undefined}>
              <a href={hrefOf({ name: "practice", area: "interviews", item: item.id })}>
                {titleOf(item, lang)}
              </a>
              <span className="iv-notifications-topic">
                {LIBRARY_WORDS[lang].topics}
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
      </div>
    </details>
  );
}
