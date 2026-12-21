import { type ReactNode, useEffect, useRef } from "react";
import { useMedia } from "../theme";
import { AccountControls } from "./AccountControls";
import { PageActionsContext } from "./PageActions";
import { SideNav } from "./SideNav";
import type { Route } from "./router";
import "./app-shell.css";

export function AppShell({
  route,
  name,
  author = false,
  onSignIn,
  onSignOut,
  children,
}: {
  route: Route;
  name: string | null;
  /** Shows the authoring link in the account menu (spec 068). */
  author?: boolean;
  onSignIn: () => void;
  onSignOut: () => void;
  children: ReactNode;
}) {
  const small = useMedia("(max-width: 900px)");
  // Keep the sidebar on library and overview pages. Detail pages use the full-width shell.
  const practiceProblem =
    route.name === "practice" &&
    (route.area === "interviews" || route.area === "modeling" || route.area === "scenarios") &&
    Boolean(route.item);
  const studio = route.name === "author";
  const systemDetail =
    route.name === "system" &&
    Boolean(route.item || route.q) &&
    !(route.section === "pattern" && route.item === "library");
  const workspace = studio || practiceProblem || route.name === "sandbox" || systemDetail;
  const narrow = small || workspace;
  const drawer = useRef<HTMLDialogElement>(null);
  const closeDrawer = () => drawer.current?.close();
  // biome-ignore lint/correctness/useExhaustiveDependencies: the drawer closes on navigation.
  useEffect(() => drawer.current?.close(), [route]);

  const navigation = (
    <SideNav
      route={route}
      signedIn={name !== null}
      onClose={narrow ? closeDrawer : undefined}
      workspaceMenu={workspace}
    />
  );
  const headerMenu = narrow && !studio && (
    <button
      type="button"
      className="shell-menu-button"
      aria-haspopup="dialog"
      aria-controls="shell-navigation"
      onClick={() => drawer.current?.showModal()}
    >
      <svg
        viewBox="0 0 16 16"
        width="16"
        height="16"
        aria-hidden="true"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.5"
      >
        <path d="M2 4h12M2 8h12M2 12h12" />
      </svg>
      <span className="visually-hidden">Menu</span>
    </button>
  );
  const account = (
    <AccountControls
      route={route}
      name={name}
      author={author}
      onSignIn={onSignIn}
      onSignOut={onSignOut}
    />
  );
  const toolbar = workspace ? (
    <button
      type="button"
      className="workspace-menu-toggle workspace-menu-tab"
      aria-haspopup="dialog"
      aria-controls="shell-navigation"
      onClick={() => drawer.current?.showModal()}
    >
      <svg
        viewBox="0 0 16 16"
        width="16"
        height="16"
        aria-hidden="true"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.5"
        strokeLinecap="round"
        strokeLinejoin="round"
      >
        <path d="m6 4 4 4-4 4" />
      </svg>
      Menu
    </button>
  ) : null;

  return (
    <div className="learn app-shell" data-workspace={workspace || undefined}>
      {narrow ? (
        <dialog
          className="shell-drawer"
          id="shell-navigation"
          aria-label="Main navigation"
          ref={drawer}
          onPointerDown={(event) => {
            if (event.target === drawer.current) closeDrawer();
          }}
        >
          {navigation}
        </dialog>
      ) : (
        navigation
      )}
      <div className="app-shell-main">
        <PageActionsContext.Provider value={{ headerMenu, toolbar, account }}>
          {children}
        </PageActionsContext.Provider>
      </div>
    </div>
  );
}
