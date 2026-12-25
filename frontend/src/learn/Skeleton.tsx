import "./skeleton.css";

function Skel({
  w = "100%",
  h = 14,
  radius = 5,
}: {
  w?: string | number;
  h?: string | number;
  radius?: number;
}) {
  return (
    <span
      className="skel-block"
      aria-hidden="true"
      style={{ width: w, height: h, borderRadius: radius }}
    />
  );
}

/** Skeleton placeholder for tabular libraries (SQL / Python / System Design lists). */
export function LibrarySkeleton({ rows = 10 }: { rows?: number }) {
  return (
    <main className="ui page skel-page" aria-busy="true" aria-label="Loading problem library">
      <div className="skel-head">
        <div className="skel-head-left">
          <Skel w={220} h={28} />
          <Skel w={310} h={10} radius={999} />
        </div>
        <Skel w={160} h={32} />
      </div>
      <div className="skel-toolbar">
        <Skel w={300} h={34} />
        <Skel w={120} h={34} />
        <Skel w={120} h={34} />
        <Skel w={240} h={34} />
      </div>
      <div className="skel-table">
        {Array.from({ length: rows }, (_, i) => (
          // biome-ignore lint/suspicious/noArrayIndexKey: static skeleton row
          <div key={i} className="skel-row">
            <Skel w={16} h={16} radius={999} />
            <Skel w={22} h={12} />
            <Skel w={`${52 + ((i * 11) % 34)}%`} h={14} />
            <Skel w={110} h={12} />
            <Skel w={58} h={20} radius={999} />
          </div>
        ))}
      </div>
    </main>
  );
}

/** Skeleton placeholder for two-pane desktop workspaces (SQL, Python, Modeling). */
export function WorkspaceSkeleton() {
  return (
    <main className="ui skel-workspace" aria-busy="true" aria-label="Loading workspace">
      <div className="skel-ws-bar">
        <Skel w={320} h={22} />
        <Skel w={180} h={30} />
      </div>
      <div className="skel-ws-body">
        <div className="skel-ws-left">
          <Skel w={72} h={22} radius={999} />
          <Skel w="88%" h={14} />
          <Skel w="96%" h={14} />
          <Skel w="74%" h={14} />
          <Skel w="100%" h={120} />
          <Skel w="100%" h={40} />
          <Skel w="100%" h={40} />
        </div>
        <div className="skel-ws-right">
          <div className="skel-ws-editor">
            <Skel w="42%" h={14} />
            <Skel w="68%" h={14} />
            <Skel w="55%" h={14} />
            <Skel w="36%" h={14} />
          </div>
          <div className="skel-ws-console">
            <Skel w={140} h={14} />
            <Skel w="92%" h={32} />
            <Skel w="92%" h={32} />
          </div>
        </div>
      </div>
    </main>
  );
}

/** Skeleton placeholder for card grids (Courses, Data Modeling, Tools). */
export function CatalogSkeleton({ cards = 6 }: { cards?: number }) {
  return (
    <main className="ui page skel-page" aria-busy="true" aria-label="Loading catalog">
      <div className="skel-head">
        <div className="skel-head-left">
          <Skel w={240} h={28} />
          <Skel w={360} h={14} />
        </div>
        <Skel w={140} h={32} />
      </div>
      <div className="skel-grid">
        {Array.from({ length: cards }, (_, i) => (
          // biome-ignore lint/suspicious/noArrayIndexKey: static skeleton card
          <div key={i} className="skel-card">
            <Skel w={90} h={12} />
            <Skel w="78%" h={18} />
            <Skel w="94%" h={13} />
            <Skel w="62%" h={13} />
          </div>
        ))}
      </div>
    </main>
  );
}
