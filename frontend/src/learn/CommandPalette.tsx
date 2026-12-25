import { useEffect, useMemo, useRef, useState } from "react";
import { useContentLang } from "../content/lang";
import { INTERVIEWS_ONLY, hrefOf } from "./router";
import "./command-palette.css";

interface PaletteItem {
  id: string;
  group: "Core" | "Scenarios" | "Architecture" | "Tools";
  label: { vi: string; en: string };
  meta: { vi: string; en: string };
  href: string;
  keywords: string;
}

const ITEMS: PaletteItem[] = [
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
    id: "roadmap",
    group: "Core",
    label: { vi: "System Design Roadmap", en: "System Design Roadmap" },
    meta: { vi: "Từ Ingestion đến Serving", en: "Ingestion to Serving" },
    href: hrefOf({ name: "system", section: "roadmap" }),
    keywords: "roadmap system design architecture",
  },
  {
    id: "patterns",
    group: "Core",
    label: { vi: "Patterns & Principles", en: "Patterns & Principles" },
    meta: { vi: "Idempotency, CDC, Quality", en: "Idempotency, CDC, Quality" },
    href: hrefOf({ name: "system", section: "pattern" }),
    keywords: "patterns principles cdc idempotency quality governance",
  },
  {
    id: "tools",
    group: "Core",
    label: { vi: "Tools Directory", en: "Tools Directory" },
    meta: { vi: "Storage, Streaming, Compute", en: "Storage, Streaming, Compute" },
    href: hrefOf({ name: "system", section: "tool" }),
    keywords: "tools stack storage streaming compute",
  },
  {
    id: "qa",
    group: "Core",
    label: { vi: "Interview Q&A", en: "Interview Q&A" },
    meta: { vi: "Ngân hàng câu hỏi phỏng vấn", en: "Concept & scenario bank" },
    href: hrefOf({ name: "practice", area: "interview-reports" }),
    keywords: "interview qa questions bank",
  },
  {
    id: "compare",
    group: "Core",
    label: { vi: "Compare & Trade-offs", en: "Compare & Trade-offs" },
    meta: { vi: "So sánh nhanh cặp công nghệ", en: "Tech trade-off sheets" },
    href: hrefOf({ name: "practice", area: "compare" }),
    keywords: "compare tradeoff vs kafka rabbitmq iceberg delta batch streaming",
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
    id: "t-lakehouse",
    group: "Tools",
    label: { vi: "Iceberg / Delta", en: "Iceberg / Delta" },
    meta: { vi: "Storage · Lakehouse", en: "Storage · Lakehouse" },
    href: hrefOf({ name: "system", section: "tool", item: "lakehouse" }),
    keywords: "iceberg delta lakehouse storage table format",
  },
  {
    id: "t-kafka",
    group: "Tools",
    label: { vi: "Kafka", en: "Kafka" },
    meta: { vi: "Streaming · Event Log", en: "Streaming · Event Log" },
    href: hrefOf({ name: "system", section: "tool", item: "kafka" }),
    keywords: "kafka streaming topics partitions lag",
  },
  {
    id: "t-spark",
    group: "Tools",
    label: { vi: "Spark", en: "Spark" },
    meta: { vi: "Compute · Batch", en: "Compute · Batch" },
    href: hrefOf({ name: "system", section: "tool", item: "spark" }),
    keywords: "spark pyspark shuffle oom skew batch",
  },
  {
    id: "t-dbt",
    group: "Tools",
    label: { vi: "dbt", en: "dbt" },
    meta: { vi: "Compute · Transform", en: "Compute · Transform" },
    href: hrefOf({ name: "system", section: "tool", item: "dbt" }),
    keywords: "dbt transform sql models tests",
  },
  {
    id: "t-airflow",
    group: "Tools",
    label: { vi: "Airflow", en: "Airflow" },
    meta: { vi: "Orchestration · DAG", en: "Orchestration · DAG" },
    href: hrefOf({ name: "system", section: "tool", item: "airflow" }),
    keywords: "airflow orchestration dag schedule backfill",
  },
  {
    id: "t-warehouse",
    group: "Tools",
    label: { vi: "Snowflake / BigQuery", en: "Snowflake / BigQuery" },
    meta: { vi: "Storage · Warehouse", en: "Storage · Warehouse" },
    href: hrefOf({ name: "system", section: "tool", item: "warehouse" }),
    keywords: "snowflake bigquery warehouse olap",
  },
];

const GROUP_LABELS: Record<PaletteItem["group"], { vi: string; en: string }> = {
  Core: { vi: "Điều hướng nhanh", en: "Core tracks" },
  Scenarios: { vi: "End-to-End Scenarios", en: "End-to-End Scenarios" },
  Architecture: { vi: "Patterns & Principles", en: "Patterns & Principles" },
  Tools: { vi: "Công cụ", en: "Tools" },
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
  for (const g of ["Core", "Scenarios", "Architecture", "Tools"] as const) {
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
                ? "Đi tới bài học, scenario, pattern hoặc công cụ…"
                : "Jump to a track, scenario, pattern, or tool…"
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
