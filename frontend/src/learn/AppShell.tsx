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
  // A workspace (the Sandbox, an interview problem) takes the whole screen, as a problem page
  // does on LeetCode: no sidebar, the navigation one tap away in the drawer (2026-12-03).
  const workspace =
    route.name === "sandbox" ||
    (route.name === "practice" && route.area === "interviews" && Boolean(route.item)) ||
    (route.name === "system" &&
      Boolean(route.q) &&
      (route.tab === "practice" || route.tab === "cases" || route.tab === "questions"));
  const narrow = small || workspace;
  const drawer = useRef<HTMLDialogElement>(null);
  const closeDrawer = () => drawer.current?.close();
  // biome-ignore lint/correctness/useExhaustiveDependencies: the drawer closes on navigation.
  useEffect(() => drawer.current?.close(), [route]);

  const navigation = (
    <SideNav route={route} signedIn={name !== null} onClose={narrow ? closeDrawer : undefined} />
  );
  const actions = (
    <>
      {small && (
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
      )}
      <AccountControls
        route={route}
        name={name}
        author={author}
        onSignIn={onSignIn}
        onSignOut={onSignOut}
      />
    </>
  );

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
        <PageActionsContext.Provider value={actions}>{children}</PageActionsContext.Provider>
      </div>
    </div>
  );
}
