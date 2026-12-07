import { PageActions } from "../PageActions";
import { hrefOf } from "../router";

export function AuthorHeader({ language }: { language: "sql" | "python" }) {
  return (
    <>
      <nav className="studio-crumb" aria-label="Đường dẫn">
        <a href={hrefOf({ name: "practice", area: "interviews" })}>Practice</a>
        <span aria-hidden="true">/</span> Studio
      </nav>
      <header className="studio-header">
        <div className="studio-title-row">
          <h1>Tạo đề</h1>
          <nav className="studio-language" aria-label="Loại đề">
            <a
              href={hrefOf({ name: "author" })}
              aria-current={language === "sql" ? "page" : undefined}
            >
              SQL
            </a>
            <a
              href={hrefOf({ name: "author", language: "python" })}
              aria-current={language === "python" ? "page" : undefined}
            >
              Python
            </a>
          </nav>
        </div>
        <div className="shell-heading-end">
          <PageActions />
        </div>
      </header>
    </>
  );
}
