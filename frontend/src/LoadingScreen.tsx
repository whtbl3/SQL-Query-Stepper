/** The route fallback uses the same inline styles and markup as the first-paint splash. */
export function LoadingScreen() {
  return (
    <main className="boot" role="status" aria-busy="true" aria-label="Loading Chalkline">
      <div className="boot-inner">
        <span className="boot-wordmark">chalkline</span>
        <div className="boot-bar" aria-hidden="true" />
      </div>
    </main>
  );
}
