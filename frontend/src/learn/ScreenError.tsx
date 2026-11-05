import { Component, type ReactNode } from "react";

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
          <h1>Màn hình này chưa tải được</h1>
          <p>
            <code>{error.message}</code>
          </p>
          <p className="meta">Quay lại trang khóa học, hoặc tải lại trang.</p>
          <p>
            <a className="btn btn-primary" href="/#/">
              Tất cả khóa học
            </a>
          </p>
        </div>
      </main>
    );
  }
}
