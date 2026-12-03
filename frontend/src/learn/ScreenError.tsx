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
