import { Fragment, useState } from "react";
import { FilterSelect } from "../FilterSelect";
import { PageActions } from "../PageActions";
import { TOOLS } from "../system/sections";
import { ReportAnswer } from "./ReportAnswer";
import copy from "./interview-qa.vi.json";
import { destinations, toolInterviewHref } from "./reportDestinations";
import questions from "./reported-prompts.json";
import "./interviews.css";
import "./interview-reports.css";

const topics: Record<string, string> = copy.topics;
const companies = [...new Set(questions.map((q) => q.company))]
  .sort()
  .map((id) => ({ id, label: id }));
const reportFile = "/reports/data-engineering-interviews.vi.md";
const fold = (text: string) =>
  text.toLocaleLowerCase("vi").normalize("NFD").replace(/\p{M}/gu, "").replaceAll("đ", "d");

export default function InterviewReports() {
  const [company, setCompany] = useState<string | null>(null);
  const [topic, setTopic] = useState("");
  const [query, setQuery] = useState("");
  const [opened, setOpened] = useState<string | null>(null);
  const needle = fold(query.trim());
  const visible = questions.filter(
    (q) =>
      (!company || q.company === company) &&
      (!topic || q.topic === topic) &&
      fold([q.question, q.company, topics[q.topic], ...q.answer].join(" ")).includes(needle),
  );

  return (
    <main className="ui page practice iv-library iv-index-page qa-library" lang="vi">
      <div className="iv-index">
        <header className="iv-library-head">
          <div className="iv-title">
            <h1>{copy.title}</h1>
          </div>
          <PageActions />
        </header>
        <div className="iv-library-tabs">
          <fieldset className="iv-lang-switch">
            <legend className="visually-hidden">{copy.filterTopic}</legend>
            {Object.entries({ "": copy.allTopics, ...topics }).map(([id, label]) => (
              <button
                key={id}
                type="button"
                aria-pressed={topic === id}
                onClick={() => {
                  setTopic(id);
                  setOpened(null);
                }}
              >
                {label}
              </button>
            ))}
          </fieldset>
        </div>
        <div className="iv-toolbar">
          <label className="iv-search">
            <svg viewBox="0 0 20 20" width="16" height="16" fill="none" aria-hidden="true">
              <circle cx="8.5" cy="8.5" r="5.5" stroke="currentColor" strokeWidth="1.5" />
              <path d="m13 13 4 4" stroke="currentColor" strokeWidth="1.5" />
            </svg>
            <span className="visually-hidden">{copy.search}</span>
            <input
              type="search"
              value={query}
              placeholder={copy.placeholder}
              onChange={(e) => {
                setQuery(e.target.value);
                setOpened(null);
              }}
            />
          </label>
          <FilterSelect
            label={copy.company}
            allLabel={copy.allCompanies}
            countWord={copy.companyUnit}
            locale="vi"
            fitViewport
            options={companies}
            value={company}
            onChange={(value) => {
              setCompany(value);
              setOpened(null);
            }}
          />
        </div>
        <div className="iv-results">
          {visible.length ? (
            <table className="iv-catalog" aria-label={copy.table}>
              <thead>
                <tr>
                  <th scope="col">{copy.question}</th>
                  <th scope="col" className="iv-topic-cell">
                    {copy.company}
                  </th>
                  <th scope="col" className="iv-topic-cell">
                    {copy.topic}
                  </th>
                </tr>
              </thead>
              <tbody className="iv-rows">
                {visible.map((q) => {
                  const expanded = opened === q.id;
                  const tool = destinations[q.id]?.tools?.[0];
                  const toolName = tool && TOOLS.find((item) => item.id === tool)?.label.vi;
                  return (
                    <Fragment key={q.id}>
                      <tr data-open={expanded || undefined}>
                        <td>
                          {tool ? (
                            <a className="qa-question" href={toolInterviewHref(tool, q.id)}>
                              <span aria-hidden="true">›</span>
                              <span>
                                {q.question}
                                <small className="iv-topic-inline">
                                  {q.company} · {toolName}
                                </small>
                              </span>
                            </a>
                          ) : (
                            <button
                              className="qa-question"
                              type="button"
                              aria-expanded={expanded}
                              aria-controls={expanded ? q.id : undefined}
                              onClick={() => setOpened(expanded ? null : q.id)}
                            >
                              <svg
                                viewBox="0 0 16 16"
                                width="16"
                                height="16"
                                fill="none"
                                aria-hidden="true"
                              >
                                <path
                                  d="m6 4 4 4-4 4"
                                  stroke="currentColor"
                                  strokeWidth="1.6"
                                  strokeLinecap="round"
                                  strokeLinejoin="round"
                                />
                              </svg>
                              <span>
                                {q.question}
                                <small className="iv-topic-inline">
                                  {q.company} · {topics[q.topic]}
                                </small>
                              </span>
                            </button>
                          )}
                        </td>
                        <td className="iv-topic-cell">{q.company}</td>
                        <td className="iv-topic-cell">
                          <span className="iv-topic-chip">{toolName ?? topics[q.topic]}</span>
                        </td>
                      </tr>
                      {expanded && (
                        <tr className="qa-expanded">
                          <td colSpan={3}>
                            <ReportAnswer question={q} />
                          </td>
                        </tr>
                      )}
                    </Fragment>
                  );
                })}
              </tbody>
            </table>
          ) : (
            <div className="iv-empty">
              {copy.empty}{" "}
              <button
                type="button"
                className="btn btn-quiet"
                onClick={() => {
                  setQuery("");
                  setTopic("");
                  setCompany(null);
                }}
              >
                {copy.reset}
              </button>
            </div>
          )}
        </div>
        <footer className="iv-pagination-footer">
          <output>
            {visible.length} {copy.unit}
          </output>
          <a href={reportFile} download>
            {copy.report}
          </a>
        </footer>
      </div>
    </main>
  );
}
