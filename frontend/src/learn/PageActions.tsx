import { type ReactNode, createContext, useContext } from "react";

type PageControls = {
  headerMenu: ReactNode;
  toolbar: ReactNode;
  account: ReactNode;
};

export const PageActionsContext = createContext<PageControls | null>(null);

/** A slot in the current page for the shared shell controls. */
export function PageActions({
  placement = "header",
  children,
}: { placement?: "header" | "toolbar" | "account"; children?: ReactNode }) {
  const actions = useContext(PageActionsContext);
  if (!actions) return null;
  if (placement === "toolbar") return actions.toolbar;
  return (
    <div className="shell-page-actions ui">
      {(placement === "header" || !actions.toolbar) && actions.headerMenu}
      {children}
      {actions.account}
    </div>
  );
}

export function PageTitleRow({ children }: { children: ReactNode }) {
  return (
    <div className="shell-title-row">
      {children}
      <PageActions />
    </div>
  );
}
