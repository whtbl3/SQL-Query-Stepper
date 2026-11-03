/** The motif (spec 042): thin stratum lines, layers that bunch and thin like bedding planes.
 *  Drawn in its own strip, never under text; the same seed always draws the same layers. */
export function Strata({ layers = 5, seed = 0 }: { layers?: number; seed?: number }) {
  const W = 1200;
  const H = 100;
  const paths: { d: string; seam: boolean }[] = [];
  let y = 6;
  for (let i = 0; i < layers; i++) {
    y += ((H - 12) / layers) * (0.55 + ((i * 37 + seed * 11) % 9) / 10);
    if (y > H - 4) break;
    let d = "";
    for (let x = 0; x <= W; x += 20) {
      const dy =
        Math.sin(x / 260 + i * 0.7 + seed) * 3.2 +
        Math.sin(x / 97 + i * 1.9) * 1.1 +
        (x / W) * (i % 2 ? -3 : 2);
      d += `${x ? "L" : "M"}${x} ${(y + dy).toFixed(2)}`;
    }
    paths.push({ d, seam: i % 3 === 0 });
  }
  return (
    <svg className="strata" viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="none" aria-hidden="true">
      {paths.map((p) => (
        <path key={p.d} d={p.d} className={p.seam ? "seam" : undefined} />
      ))}
    </svg>
  );
}
