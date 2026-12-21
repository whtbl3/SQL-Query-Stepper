import { Component, type ReactNode } from "react";
import { PageTitleRow } from "./PageActions";

/** If a screen fails to draw, say so and how to go on, instead of a blank or frozen page;
 *  the message is what to report. Keyed by route, so the next screen starts clean. */
export class ScreenError extends Component<{ children: ReactNode }, { error: Error | null }> {
  state = { error: null as Error | null };

  static getDerivedStateFromError(error: Error) {
    return { error };
  }

  render() {
    const { error } = this.state;
    if (!error) return this.props.children;
    return (
      <main className="ui page">
        <div className="empty-note" role="alert">
          <PageTitleRow>
            <h1>This screen did not load</h1>
          </PageTitleRow>
          <p>
            <code>{error.message}</code>
          </p>
          <p className="meta">Go back to the courses, or reload the page.</p>
          <p>
            <a className="btn btn-primary" href="/#/">
              All courses
            </a>
          </p>
        </div>
      </main>
    );
  }
}

/** The last guard, around the whole app (2026-12-04): an error outside a screen, in the shell
 *  or while React swaps one screen for the next, would otherwise leave an empty page that
 *  Back and Forward cannot bring back. It shows the message, and any change of address
 *  reloads the page, so the browser's own buttons work again. */
export class AppError extends Component<{ children: ReactNode }, { error: Error | null }> {
  state = { error: null as Error | null };

  static getDerivedStateFromError(error: Error) {
    return { error };
  }

  componentDidCatch(error: Error) {
    console.error("Chalkline: the app stopped drawing", error);
    const reload = () => window.location.reload();
    window.addEventListener("hashchange", reload);
    window.addEventListener("popstate", reload);
  }

  render() {
    const { error } = this.state;
    if (!error) return this.props.children;
    return (
      <main className="ui page">
        <div className="empty-note" role="alert">
          <h1>This page did not load</h1>
          <p>
            <code>{error.message}</code>
          </p>
          <p className="meta">Reload to go on; Back and Forward reload too.</p>
          <p>
            <button
              type="button"
              className="btn btn-primary"
              onClick={() => window.location.reload()}
            >
              Reload
            </button>
          </p>
        </div>
      </main>
    );
  }
}
