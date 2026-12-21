import type { ReactNode } from "react";
import { PageActions } from "./PageActions";
import "./practice.css";

/** The head a Practice page opens with, the same as the Interviews library's: the title, a
 *  quiet count beside it and the page-wide controls on the right (owner, 2026-12-03: "đồng bộ
 *  với mấy chỗ khác"). Shared by Data Modeling and the Data Engineer track. */
export function PracticeHero({ title, children }: { title: string; children?: ReactNode }) {
  return (
    <header className="practice-hero">
      <div className="practice-title">
        <h1 id="practice-title">{title}</h1>
        {children}
      </div>
      <PageActions />
    </header>
  );
}
