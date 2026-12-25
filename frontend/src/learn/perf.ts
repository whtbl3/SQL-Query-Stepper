/** Zero-dependency real-user Web Vitals collector stored on `window.__chalklinePerf`.
 *  Tracks FCP, LCP, CLS, and INP without loading any third-party script. */

interface PerfSnapshot {
  fcp?: number;
  lcp?: number;
  cls?: number;
  inp?: number;
}

declare global {
  interface Window {
    __chalklinePerf?: PerfSnapshot;
  }
}

let installed = false;

export function installPerfMonitor(): void {
  if (installed || typeof window === "undefined" || typeof PerformanceObserver === "undefined") {
    return;
  }
  installed = true;
  const metrics: PerfSnapshot = {};
  window.__chalklinePerf = metrics;

  const observe = (type: string, onEntry: (entry: PerformanceEntry) => void) => {
    try {
      const po = new PerformanceObserver((list) => {
        for (const entry of list.getEntries()) onEntry(entry);
      });
      po.observe({ type, buffered: true });
    } catch {
      // Unsupported entry type in this browser.
    }
  };

  observe("paint", (entry) => {
    if (entry.name === "first-contentful-paint") {
      metrics.fcp = Math.round(entry.startTime);
    }
  });

  observe("largest-contentful-paint", (entry) => {
    metrics.lcp = Math.round(entry.startTime);
  });

  let clsValue = 0;
  observe("layout-shift", (entry) => {
    const shift = entry as PerformanceEntry & { value?: number; hadRecentInput?: boolean };
    if (!shift.hadRecentInput && typeof shift.value === "number") {
      clsValue += shift.value;
      metrics.cls = Math.round(clsValue * 10000) / 10000;
    }
  });

  observe("event", (entry) => {
    const ev = entry as PerformanceEntry & { duration?: number };
    if (
      typeof ev.duration === "number" &&
      (metrics.inp === undefined || ev.duration > metrics.inp)
    ) {
      metrics.inp = Math.round(ev.duration);
    }
  });
}
