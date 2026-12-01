import type { ContentLang } from "./lang";
import "./sql-diagram-tokens.css";
import "./database-architecture-diagram.css";

export const databaseArchitectureImage = "/images/lessons/sql-basic-database-request-flow.svg";

const text = {
  vi: {
    application: "Ứng dụng",
    storefront: "Website đặt hàng",
    request: "Yêu cầu SQL",
    result: "Kết quả",
    responsibilities: [
      "Xử lý truy vấn",
      "Kiểm tra ràng buộc",
      "Quản lý giao dịch",
      "Kiểm soát truy cập",
    ],
    storage: "PostgreSQL đọc và ghi các bảng.",
    database: "Cơ sở dữ liệu",
  },
  en: {
    application: "Application",
    storefront: "Storefront website",
    request: "SQL Request",
    result: "Result",
    responsibilities: [
      "Query Processing",
      "Constraint Checking",
      "Transaction Management",
      "Access Control",
    ],
    storage: "PostgreSQL reads and writes the tables.",
    database: "Database",
  },
};

const tables = ["customers", "orders", "products"];
const exchangeArrow = (
  <svg viewBox="0 0 12 38" aria-hidden="true">
    <path d="M6 1v35m-4-5 4 5 4-5" />
  </svg>
);

export function DatabaseArchitectureDiagram({
  lang,
  description,
}: { lang: ContentLang; description: string }) {
  const label = text[lang];
  return (
    <figure className="database-architecture" aria-label={description} lang={lang}>
      <div className="database-architecture__layer">
        <div className="database-architecture__heading">
          <svg viewBox="0 0 20 20" aria-hidden="true">
            <rect x="2" y="3" width="16" height="11" rx="2" />
            <path d="M10 14v3m-3 0h6" />
          </svg>
          <span>{label.application}</span>
        </div>
        <div className="database-architecture__subtitle">{label.storefront}</div>
      </div>

      <div className="database-architecture__exchange">
        <div className="database-architecture__request">
          <span>{label.request}</span>
          {exchangeArrow}
        </div>
        <div className="database-architecture__result">
          {exchangeArrow}
          <span>{label.result}</span>
        </div>
      </div>

      <div className="database-architecture__layer database-architecture__engine">
        <div className="database-architecture__heading">PostgreSQL — DBMS</div>
        <ul className="database-architecture__responsibilities">
          {label.responsibilities.map((responsibility) => (
            <li key={responsibility}>{responsibility}</li>
          ))}
        </ul>
      </div>

      <div className="database-architecture__storage">
        <svg viewBox="0 0 20 24" aria-hidden="true">
          <path d="M6 3v17m-3-4 3 4 3-4m5 4V3m-3 4 3-4 3 4" />
        </svg>
        <span className="visually-hidden">{label.storage}</span>
      </div>

      <div className="database-architecture__layer">
        <div className="database-architecture__heading">
          <svg viewBox="0 0 20 20" aria-hidden="true">
            <ellipse cx="10" cy="5" rx="5.5" ry="2.5" />
            <path d="M4.5 5v10c0 3.25 11 3.25 11 0V5M4.5 10c0 3.25 11 3.25 11 0" />
          </svg>
          <span>{label.database}</span>
        </div>
        <div className="database-architecture__subtitle">Chalkline Store</div>
        <ul className="database-architecture__tables">
          {tables.map((table) => (
            <li key={table}>{table}</li>
          ))}
        </ul>
      </div>
    </figure>
  );
}
