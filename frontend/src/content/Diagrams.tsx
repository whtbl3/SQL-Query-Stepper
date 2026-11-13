/** Small teaching diagrams written in a lesson's Markdown (2026-11-13), drawn instead of
 *  box-drawing characters that only line up in some fonts.
 *
 *  ```refs                       names that refer to an object, one object per line;
 *  previous_score, score -> 10   "@ caption" starts a new step, captioned
 *  @ After score = score + 5
 *  score -> 15
 *  ```
 *
 *  ```chain                      values joined by the step that leads from one to the next
 *  0 +30 30 +20 50
 *  ```
 */

interface RefGroup {
  caption: string | null;
  objects: { names: string[]; value: string }[];
}

function parseRefs(source: string): RefGroup[] {
  const groups: RefGroup[] = [{ caption: null, objects: [] }];
  for (const raw of source.split("\n")) {
    const line = raw.trim();
    if (!line) continue;
    if (line.startsWith("@")) {
      groups.push({ caption: line.slice(1).trim(), objects: [] });
      continue;
    }
    const [names, value] = line.split("->").map((part) => part.trim());
    if (!names || value === undefined) continue;
    groups[groups.length - 1].objects.push({
      names: names.split(",").map((name) => name.trim()),
      value,
    });
  }
  return groups.filter((group) => group.objects.length > 0);
}

export function RefsDiagram({ source }: { source: string }) {
  const groups = parseRefs(source);
  return (
    <figure className="lesson-diagram refs-diagram">
      {groups.map((group, g) => (
        // biome-ignore lint/suspicious/noArrayIndexKey: groups are fixed by the lesson text
        <div key={g} className="refs-step">
          {group.caption && <figcaption>{group.caption}</figcaption>}
          {group.objects.map((object, o) => (
            // biome-ignore lint/suspicious/noArrayIndexKey: objects are fixed by the lesson text
            <div key={o} className="refs-row" data-shared={object.names.length > 1 || undefined}>
              <ul className="refs-names">
                {object.names.map((name) => (
                  <li key={name}>
                    <code>{name}</code>
                  </li>
                ))}
              </ul>
              <span className="refs-link" aria-hidden="true">
                <span className="refs-arrow" />
              </span>
              <span className="refs-object">
                <code>{object.value}</code>
              </span>
              <span className="visually-hidden">
                {object.names.join(" and ")}
                {object.names.length > 1 ? " refer to " : " refers to "}
                {object.value}
              </span>
            </div>
          ))}
        </div>
      ))}
    </figure>
  );
}

export function ChainDiagram({ source }: { source: string }) {
  const tokens = source.trim().split(/\s+/);
  return (
    <figure className="lesson-diagram chain-diagram">
      <ol>
        {tokens.map((token, i) =>
          i % 2 === 0 ? (
            // biome-ignore lint/suspicious/noArrayIndexKey: tokens are fixed by the lesson text
            <li key={i} className="chain-value">
              <code>{token}</code>
            </li>
          ) : (
            // biome-ignore lint/suspicious/noArrayIndexKey: tokens are fixed by the lesson text
            <li key={i} className="chain-step" aria-label={`then ${token}`}>
              <span>{token}</span>
            </li>
          ),
        )}
      </ol>
    </figure>
  );
}
