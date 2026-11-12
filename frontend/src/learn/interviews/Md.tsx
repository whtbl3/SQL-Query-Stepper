import type { ReactNode } from "react";
import type { MarkdownNode } from "../../content/contract";
import { SqlCode } from "../SqlCode";

/** Parsed Markdown as React elements only: no HTML renderer and no innerHTML. */
export function Md({ nodes }: { nodes: MarkdownNode[] }) {
  const render = (node: MarkdownNode, key: number): ReactNode => {
    const children = node.children?.map(render);
    const attrs = node.attrs;
    switch (node.type) {
      case "text":
        return node.raw;
      case "softbreak":
        return "\n";
      case "linebreak":
        return <br key={key} />;
      case "paragraph":
        return <p key={key}>{children}</p>;
      case "heading":
        return <h3 key={key}>{children}</h3>;
      case "codespan":
        return <code key={key}>{node.raw}</code>;
      case "strong":
        return <strong key={key}>{children}</strong>;
      case "emphasis":
        return <em key={key}>{children}</em>;
      case "strikethrough":
        return <del key={key}>{children}</del>;
      case "thematic_break":
        return <hr key={key} />;
      case "block_quote":
        return <blockquote key={key}>{children}</blockquote>;
      case "list":
        return attrs?.ordered ? (
          <ol key={key} start={attrs.start}>
            {children}
          </ol>
        ) : (
          <ul key={key}>{children}</ul>
        );
      case "list_item":
        return <li key={key}>{children}</li>;
      case "link":
        return (
          <a key={key} href={attrs?.url} target="_blank" rel="noreferrer">
            {children}
          </a>
        );
      case "image":
        return <img key={key} src={attrs?.url} alt="" loading="lazy" />;
      case "block_code":
        return ["sql", "postgres", "postgresql", "mysql"].includes(
          attrs?.info?.split(" ")[0]?.toLowerCase() ?? "",
        ) ? (
          <SqlCode key={key} code={(node.raw ?? "").replace(/\n+$/, "")} />
        ) : (
          <pre key={key}>
            <code>{node.raw}</code>
          </pre>
        );
      case "table":
        return (
          <div key={key} className="iv-input-scroll">
            <table>{children}</table>
          </div>
        );
      case "table_head":
        return (
          <thead key={key}>
            <tr>{children}</tr>
          </thead>
        );
      case "table_body":
        return <tbody key={key}>{children}</tbody>;
      case "table_row":
        return <tr key={key}>{children}</tr>;
      case "table_cell":
        return attrs?.head ? <th key={key}>{children}</th> : <td key={key}>{children}</td>;
      default:
        return children ? <div key={key}>{children}</div> : null;
    }
  };
  return <div className="iv-md">{nodes.map(render)}</div>;
}
