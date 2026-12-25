import { PageActions } from "../PageActions";
import { hrefOf } from "../router";

export function AuthorHeader({ language }: { language: "sql" | "python" }) {
  return (
    <header className="studio-header">
      <div className="studio-header-start">
        <nav className="studio-crumb" aria-label="Đường dẫn">
          <a href={hrefOf({ name: "practice", area: "interviews" })}>Practice</a>
          <span aria-hidden="true">/</span>
          <span>Studio</span>
        </nav>
        <span className="studio-sep" aria-hidden="true" />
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
      </div>
      <div className="shell-heading-end">
        <PageActions />
      </div>
    </header>
  );
}
