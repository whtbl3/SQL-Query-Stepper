import { type ReactNode, createContext, useContext } from "react";

export const PageActionsContext = createContext<ReactNode>(null);

/** A slot in the current page's title or toolbar for the shared shell controls. */
export function PageActions() {
  const actions = useContext(PageActionsContext);
  return actions ? <div className="shell-page-actions ui">{actions}</div> : null;
}

export function PageTitleRow({ children }: { children: ReactNode }) {
  return (
    <div className="shell-title-row">
      {children}
      <PageActions />
    </div>
  );
}
