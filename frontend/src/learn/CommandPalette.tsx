import { useEffect, useMemo, useRef, useState } from "react";
import { useContentLang } from "../content/lang";
import { INTERVIEWS_ONLY, hrefOf } from "./router";
import "./command-palette.css";

interface PaletteItem {
  id: string;
  group: "Core" | "Scenarios" | "Architecture" | "Roadmap";
  label: { vi: string; en: string };
  meta: { vi: string; en: string };
  href: string;
  keywords: string;
}

const ITEMS: PaletteItem[] = [
  {
    id: "roadmap",
    group: "Core",
    label: { vi: "Data Engineer Roadmap", en: "Data Engineer Roadmap" },
    meta: { vi: "8 chặng · 39 cột mốc", en: "8 stages · 39 milestones" },
    href: hrefOf({ name: "system", section: "roadmap" }),
    keywords: "roadmap data engineer path learning spark sql kafka dbt airflow lakehouse",
  },
  {
    id: "scenarios",
    group: "Core",
    label: { vi: "End-to-End Scenarios", en: "End-to-End Scenarios" },
    meta: { vi: "Full-Loop · 4 chặng", en: "Full-Loop · 4 stages" },
    href: hrefOf({ name: "practice", area: "scenarios" }),
    keywords: "full loop scenario e2e end-to-end shopflow pulseweb veloride",
  },
  {
    id: "interviews",
    group: "Core",
    label: { vi: "SQL & Python / Spark", en: "SQL & Python / Spark" },
    meta: { vi: "251+ bài luyện code", en: "251+ coding problems" },
    href: hrefOf({ name: "practice", area: "interviews" }),
    keywords: "sql python spark pandas duckdb postgres practice library",
  },
  {
    id: "modeling",
    group: "Core",
    label: { vi: "Data Modeling", en: "Data Modeling" },
    meta: { vi: "ERD, Star Schema, SCD", en: "ERD, Star Schema, SCD" },
    href: hrefOf({ name: "practice", area: "modeling" }),
    keywords: "model erd star schema fact dim scd grain",
  },
  {
    id: "troubleshooting",
    group: "Core",
    label: { vi: "Troubleshooting", en: "Troubleshooting" },
    meta: { vi: "Spark OOM, Skew, Kafka Lag", en: "Spark OOM, Skew, Kafka Lag" },
    href: hrefOf({ name: "practice", area: "troubleshooting" }),
    keywords: "debug incident oom skew lag small files war room",
  },
  {
    id: "sandbox",
    group: "Core",
    label: { vi: "SQL Sandbox", en: "SQL Sandbox" },
    meta: { vi: "Chạy & soi từng bước SQL", en: "Step through SQL queries" },
    href: hrefOf({ name: "sandbox" }),
    keywords: "sandbox playground stepper duckdb query",
  },
  {
    id: "patterns",
    group: "Core",
    label: { vi: "Patterns & Principles", en: "Patterns & Principles" },
    meta: { vi: "Idempotency, CDC, Quality", en: "Idempotency, CDC, Quality" },
    href: hrefOf({ name: "system", section: "pattern" }),
    keywords: "patterns principles cdc idempotency quality governance",
  },
  ...(!INTERVIEWS_ONLY
    ? [
        {
          id: "home",
          group: "Core" as const,
          label: { vi: "Courses / Home", en: "Courses / Home" },
          meta: { vi: "Lộ trình SQL & Python", en: "SQL & Python courses" },
          href: hrefOf({ name: "home" }),
          keywords: "home courses learning",
        },
      ]
    : []),
  {
    id: "profile",
    group: "Core",
    label: { vi: "Profile & Progress", en: "Profile & Progress" },
    meta: { vi: "Streak, XP, Chalk", en: "Streak, XP, Chalk" },
    href: hrefOf({ name: "profile" }),
    keywords: "profile account streak xp chalk heatmap",
  },
  {
    id: "sc-ecom",
    group: "Scenarios",
    label: { vi: "ShopFlow: E-Commerce Platform", en: "ShopFlow: E-Commerce Platform" },
    meta: { vi: "CDC · Iceberg · Star Schema", en: "CDC · Iceberg · Star Schema" },
    href: hrefOf({ name: "practice", area: "scenarios", item: "ecommerce-platform" }),
    keywords: "shopflow ecommerce orders revenue",
  },
  {
    id: "sc-click",
    group: "Scenarios",
    label: { vi: "PulseWeb: Clickstream Analytics", en: "PulseWeb: Clickstream Analytics" },
    meta: { vi: "Kafka · Sessionization · Funnel", en: "Kafka · Sessionization · Funnel" },
    href: hrefOf({ name: "practice", area: "scenarios", item: "clickstream-analytics" }),
    keywords: "pulseweb clickstream events session funnel",
  },
  {
    id: "sc-ride",
    group: "Scenarios",
    label: { vi: "VeloRide: Real-Time Mobility", en: "VeloRide: Real-Time Mobility" },
    meta: { vi: "Streaming · Dispatch · SLA", en: "Streaming · Dispatch · SLA" },
    href: hrefOf({ name: "practice", area: "scenarios", item: "ride-hailing" }),
    keywords: "veloride ride hailing mobility trips drivers",
  },
  {
    id: "p-idem",
    group: "Architecture",
    label: { vi: "Idempotency", en: "Idempotency" },
    meta: { vi: "Pattern", en: "Pattern" },
    href: hrefOf({ name: "system", section: "pattern", item: "idempotency" }),
    keywords: "idempotency merge overwrite exactly once",
  },
  {
    id: "p-ing",
    group: "Architecture",
    label: { vi: "Ingestion & CDC", en: "Ingestion & CDC" },
    meta: { vi: "Pattern", en: "Pattern" },
    href: hrefOf({ name: "system", section: "pattern", item: "ingestion" }),
    keywords: "ingestion full incremental cdc debezium",
  },
  {
    id: "p-dq",
    group: "Architecture",
    label: { vi: "Data Quality", en: "Data Quality" },
    meta: { vi: "Pattern", en: "Pattern" },
    href: hrefOf({ name: "system", section: "pattern", item: "data-quality" }),
    keywords: "data quality wap schema contract",
  },
  {
    id: "p-gov",
    group: "Architecture",
    label: { vi: "Governance", en: "Governance" },
    meta: { vi: "Pattern", en: "Pattern" },
    href: hrefOf({ name: "system", section: "pattern", item: "governance" }),
    keywords: "governance catalog lineage pii access",
  },
  {
    id: "rm-sql",
    group: "Roadmap",
    label: { vi: "SQL for Data Engineers", en: "SQL for Data Engineers" },
    meta: { vi: "01 · Foundations", en: "01 · Foundations" },
    href: hrefOf({ name: "system", section: "roadmap", item: "foundations", sub: "sql-for-de" }),
    keywords: "sql window cte explain join dedup",
  },
  {
    id: "rm-star",
    group: "Roadmap",
    label: { vi: "Star Schema & SCD", en: "Star Schema & SCD" },
    meta: { vi: "02 · Data Modeling", en: "02 · Data Modeling" },
    href: hrefOf({ name: "system", section: "roadmap", item: "modeling", sub: "star-schema" }),
    keywords: "star schema snowflake fact dim scd",
  },
  {
    id: "rm-formats",
    group: "Roadmap",
    label: { vi: "Parquet, ORC & Avro", en: "Parquet, ORC & Avro" },
    meta: { vi: "03 · Storage & Lakehouse", en: "03 · Storage & Lakehouse" },
    href: hrefOf({ name: "system", section: "roadmap", item: "batch", sub: "file-formats" }),
    keywords: "parquet orc avro columnar storage format",
  },
  {
    id: "rm-shuffle",
    group: "Roadmap",
    label: { vi: "Spark Shuffle & Partition", en: "Spark Shuffle & Partition" },
    meta: { vi: "05 · Batch & Spark", en: "05 · Batch & Spark" },
    href: hrefOf({ name: "system", section: "roadmap", item: "batch", sub: "shuffle-partition" }),
    keywords: "spark narrow wide shuffle skew partition broadcast",
  },
  {
    id: "rm-trino",
    group: "Roadmap",
    label: { vi: "Trino, DuckDB & dbt Engines", en: "Trino, DuckDB & dbt Engines" },
    meta: { vi: "05 · Batch & Spark", en: "05 · Batch & Spark" },
    href: hrefOf({ name: "system", section: "roadmap", item: "batch", sub: "trino-duckdb" }),
    keywords: "trino duckdb dbt sql engine transformation",
  },
  {
    id: "rm-stream",
    group: "Roadmap",
    label: { vi: "Batch vs Streaming", en: "Batch vs Streaming" },
    meta: { vi: "07 · Streaming & Real-Time", en: "07 · Streaming & Real-Time" },
    href: hrefOf({
      name: "system",
      section: "roadmap",
      item: "batch",
      sub: "batch-vs-streaming",
    }),
    keywords: "batch streaming micro-batch kafka flink latency",
  },
];

const GROUP_LABELS: Record<PaletteItem["group"], { vi: string; en: string }> = {
  Core: { vi: "Điều hướng nhanh", en: "Core tracks" },
  Scenarios: { vi: "End-to-End Scenarios", en: "End-to-End Scenarios" },
  Architecture: { vi: "Patterns & Principles", en: "Patterns & Principles" },
  Roadmap: { vi: "Lộ trình Data Engineer", en: "Data Engineer Roadmap" },
};

const fold = (s: string) =>
  s.toLocaleLowerCase("vi").normalize("NFD").replace(/\p{M}/gu, "").replaceAll("đ", "d");

/** Zero-animation keyboard-first quick jump palette (Ctrl+K / Cmd+K). */
export function CommandPalette({ open, onClose }: { open: boolean; onClose: () => void }) {
  const [lang] = useContentLang();
  const [query, setQuery] = useState("");
  const [active, setActive] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (!open) return;
    setQuery("");
    setActive(0);
    inputRef.current?.focus();
    const overflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => {
      document.body.style.overflow = overflow;
    };
  }, [open]);

  const filtered = useMemo(() => {
    const q = fold(query.trim());
    if (!q) return ITEMS;
    return ITEMS.filter((item) =>
      fold(
        `${item.label.en} ${item.label.vi} ${item.meta.en} ${item.meta.vi} ${item.keywords}`,
      ).includes(q),
    );
  }, [query]);

  if (!open) return null;

  const grouped: { group: PaletteItem["group"]; items: { item: PaletteItem; index: number }[] }[] =
    [];
  let cursor = 0;
  for (const g of ["Core", "Scenarios", "Architecture", "Roadmap"] as const) {
    const matches = filtered.filter((item) => item.group === g);
    if (!matches.length) continue;
    grouped.push({
      group: g,
      items: matches.map((item) => ({ item, index: cursor++ })),
    });
  }

  const go = (href: string) => {
    onClose();
    window.location.assign(href);
  };

  return (
    <dialog open className="ui cmd-backdrop" aria-label="Quick Jump">
      <button
        type="button"
        className="cmd-scrim"
        tabIndex={-1}
        aria-hidden="true"
        onClick={onClose}
      />
      <div className="cmd-panel">
        <div className="cmd-search-row">
          <svg
            viewBox="0 0 24 24"
            width="16"
            height="16"
            aria-hidden="true"
            fill="none"
            stroke="currentColor"
            strokeWidth="1.75"
            strokeLinecap="round"
            strokeLinejoin="round"
          >
            <circle cx="11" cy="11" r="7" />
            <path d="m20 20-3.5-3.5" />
          </svg>
          <input
            ref={inputRef}
            type="search"
            value={query}
            placeholder={
              lang === "vi"
                ? "Đi tới roadmap, scenario, pattern hoặc bài luyện…"
                : "Jump to roadmap, scenario, pattern, or practice…"
            }
            onChange={(e) => {
              setQuery(e.target.value);
              setActive(0);
            }}
            onKeyDown={(e) => {
              if (e.key === "Escape") {
                e.preventDefault();
                onClose();
              } else if (e.key === "ArrowDown") {
                e.preventDefault();
                setActive((i) => (filtered.length ? (i + 1) % filtered.length : 0));
              } else if (e.key === "ArrowUp") {
                e.preventDefault();
                setActive((i) =>
                  filtered.length ? (i - 1 + filtered.length) % filtered.length : 0,
                );
              } else if (e.key === "Enter" && filtered[active]) {
                e.preventDefault();
                go(filtered[active].href);
              }
            }}
          />
          <kbd>Esc</kbd>
        </div>
        <div className="cmd-results">
          {filtered.length === 0 ? (
            <p className="cmd-empty">
              {lang === "vi" ? "Không tìm thấy mục phù hợp." : "No matching destinations."}
            </p>
          ) : (
            grouped.map(({ group, items }) => (
              <div key={group} className="cmd-group">
                <p className="cmd-group-label">{GROUP_LABELS[group][lang]}</p>
                {items.map(({ item, index }) => (
                  <a
                    key={item.id}
                    href={item.href}
                    className="cmd-item"
                    data-active={index === active || undefined}
                    onMouseEnter={() => setActive(index)}
                    onClick={onClose}
                  >
                    <span className="cmd-item-label">{item.label[lang]}</span>
                    <span className="cmd-item-meta">{item.meta[lang]}</span>
                  </a>
                ))}
              </div>
            ))
          )}
        </div>
        <footer className="cmd-foot">
          <span>
            <kbd>↑</kbd> <kbd>↓</kbd> {lang === "vi" ? "di chuyển" : "navigate"}
          </span>
          <span>
            <kbd>↵</kbd> {lang === "vi" ? "mở" : "open"}
          </span>
          <span>
            <kbd>[</kbd> {lang === "vi" ? "thu/mở menu" : "toggle menu"}
          </span>
        </footer>
      </div>
    </dialog>
  );
}
