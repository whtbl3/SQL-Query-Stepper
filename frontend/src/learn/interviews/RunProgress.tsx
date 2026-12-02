import { useEffect, useState } from "react";

/** A run in progress (2026-12-02): a moving bar and the seconds so far. The server answers a
 * run in one piece, so there is no true percentage to show; the clock shows it is alive. */
export function RunProgress({ label }: { label: string }) {
  const [started] = useState(() => performance.now());
  const [elapsed, setElapsed] = useState(0);
  useEffect(() => {
    const timer = window.setInterval(() => setElapsed(performance.now() - started), 100);
    return () => window.clearInterval(timer);
  }, [started]);
  return (
    <div className="iv-progress" role="status" aria-live="polite">
      <div className="iv-progress-bar" aria-hidden="true">
        <span />
      </div>
      <p>
        {label} <span className="iv-progress-time">{(elapsed / 1000).toFixed(1)} s</span>
      </p>
    </div>
  );
}
