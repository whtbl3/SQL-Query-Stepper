import {
  Background,
  BackgroundVariant,
  BaseEdge,
  type Connection,
  ConnectionMode,
  Controls,
  type Edge,
  type EdgeChange,
  EdgeLabelRenderer,
  type EdgeProps,
  type FinalConnectionState,
  Handle,
  MarkerType,
  type Node,
  type NodeChange,
  type NodeProps,
  Position,
  ReactFlow,
  ReactFlowProvider,
  applyNodeChanges,
  getSmoothStepPath,
  useNodesInitialized,
  useReactFlow,
  useStore,
  useUpdateNodeInternals,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import {
  type KeyboardEvent,
  type MutableRefObject,
  createContext,
  useContext,
  useEffect,
  useId,
  useMemo,
  useRef,
  useState,
} from "react";
import type { Column, Table } from "./grade";

/** A table on the canvas: its columns and where it sits (spec 052, the diagram editor). */
export type PlacedTable = Table & { x?: number; y?: number };

export const TYPES = [
  "STRING",
  "INT",
  "BIGINT",
  "DECIMAL",
  "DOUBLE",
  "DATE",
  "TIMESTAMP",
  "BOOLEAN",
];
export const NAME = /^[A-Za-z_][A-Za-z0-9_]*$/;
const NAME_RULE = "Use letters, digits and underscores only, starting with a letter or _.";
const ALIASES: Record<string, string> = {
  text: "STRING",
  varchar: "STRING",
  char: "STRING",
  integer: "INT",
  float: "DOUBLE",
  real: "DOUBLE",
  numeric: "DECIMAL",
  datetime: "TIMESTAMP",
  bool: "BOOLEAN",
};

/** "customer_id int" → a column; the type is optional (STRING) and may be an alias. */
export function parseColumn(text: string): Column | string {
  const [name = "", rawType = "", ...rest] = text.trim().split(/\s+/);
  if (!NAME.test(name)) return NAME_RULE;
  if (rest.length) return "Type the column name, then its type, e.g. customer_id int";
  const type = rawType
    ? (TYPES.find((t) => t === rawType.toUpperCase()) ?? ALIASES[rawType.toLowerCase()])
    : "STRING";
  if (!type) return `Unknown type ${rawType}. Use: ${TYPES.join(", ").toLowerCase()}.`;
  return { name, type };
}

const refTable = (ref: string) => ref.split(".")[0] ?? "";
const refColumn = (ref: string) => ref.split(".").slice(1).join(".");
const ROW = 32;
const HEAD = 44;
const FOOT = 40;
const WIDTH = 320;
const GAP_X = 120;
const GAP_Y = 48;

/** Places tables that have no place yet, in layers: tables that point at others to the
 *  left of the tables they point at (a fact left of its dimensions). `all` re-places every
 *  table (Auto layout). */
export function layout(tables: PlacedTable[], all = false): PlacedTable[] {
  if (!all && tables.every((t) => t.x !== undefined && t.y !== undefined)) return tables;
  const byName = new Map(tables.map((t) => [t.name.toLowerCase(), t]));
  const depth = new Map<string, number>();
  const visit = (t: PlacedTable, seen: Set<string>): number => {
    const key = t.name.toLowerCase();
    const known = depth.get(key);
    if (known !== undefined) return known;
    if (seen.has(key)) return 0;
    seen.add(key);
    let d = 0;
    for (const c of t.columns) {
      const target = c.ref ? byName.get(refTable(c.ref).toLowerCase()) : undefined;
      if (target && target !== t) d = Math.max(d, 1 + visit(target, seen));
    }
    depth.set(key, d);
    return d;
  };
  for (const t of tables) visit(t, new Set());
  const max = Math.max(0, ...depth.values());
  const columnY: number[] = [];
  return tables.map((t) => {
    if (!all && t.x !== undefined && t.y !== undefined) return t;
    const col = max - (depth.get(t.name.toLowerCase()) ?? 0);
    const y = columnY[col] ?? 0;
    columnY[col] = y + HEAD + FOOT + ROW * Math.max(1, t.columns.length) + GAP_Y;
    return { ...t, x: col * (WIDTH + GAP_X), y };
  });
}

/** The key a column's name points at, when exactly one fits: a primary key of the same
 *  name in another table (customer_id → dim_customers.customer_id), else, for `<x>_id`,
 *  the primary key of a table named `<x>`, `<x>s`, `dim_<x>`… (customer_id → customers.id). */
export function keyFor(tables: Table[], table: string, column: string): string | undefined {
  const lower = column.toLowerCase();
  const others = tables.filter((t) => t.name !== table);
  const keysOf = (list: Table[], test: (c: Column) => boolean) =>
    list.flatMap((t) => t.columns.filter((c) => c.pk && test(c)).map((c) => `${t.name}.${c.name}`));
  const same = keysOf(others, (c) => c.name.toLowerCase() === lower);
  if (same.length) return same.length === 1 ? same[0] : undefined;
  const stem = /^(.+)_id$/.exec(lower)?.[1];
  if (!stem) return undefined;
  const names = new Set([
    stem,
    `${stem}s`,
    `${stem}es`,
    `dim_${stem}`,
    `dim_${stem}s`,
    `hub_${stem}`,
  ]);
  const hits = keysOf(
    others.filter((t) => names.has(t.name.toLowerCase())),
    () => true,
  );
  return hits.length === 1 ? hits[0] : undefined;
}

/* ---------- Column types, drawn as the Sandbox draws them ---------- */

type Kind = "number" | "text" | "date" | "time" | "bool";
const KIND: Record<string, Kind> = {
  STRING: "text",
  INT: "number",
  BIGINT: "number",
  DECIMAL: "number",
  DOUBLE: "number",
  DATE: "date",
  TIMESTAMP: "time",
  BOOLEAN: "bool",
};

/** The Sandbox's column-kind mark (DataTable's KindIcon): letters where they read well,
 *  a calendar for a date, a clock for a timestamp. */
export function TypeGlyph({ type }: { type: string }) {
  const kind = KIND[type] ?? "text";
  const glyph =
    kind === "date" ? (
      <svg viewBox="0 0 16 16" width="13" height="13" aria-hidden="true">
        <path
          d="M2.5 4h11v9.5h-11z M2.5 7h11 M5.5 2.5v3 M10.5 2.5v3"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.5"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
    ) : kind === "time" ? (
      <svg viewBox="0 0 16 16" width="13" height="13" aria-hidden="true">
        <circle cx="8" cy="8" r="5.6" fill="none" stroke="currentColor" strokeWidth="1.5" />
        <path
          d="M8 5v3.2l2.2 1.4"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.5"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
    ) : (
      { number: "#", text: "A", bool: "1|0" }[kind]
    );
  return (
    <span className={`er-kind kind-${kind}`} aria-hidden="true">
      {glyph}
    </span>
  );
}

/** A key a foreign key may point at. */
export interface KeyOption {
  ref: string;
  table: string;
  column: string;
  type: string;
}
const SUFFIX = /_(id|key|sk|fk|ref|code|no|num)$/;
const PREFIX = /^(dim|fact|d|f|hub|sat|lnk|link|stg|ref)_/;
const singular = (word: string) =>
  word.endsWith("ies")
    ? `${word.slice(0, -3)}y`
    : /(s|x|z|ch|sh)es$/.test(word)
      ? word.slice(0, -2)
      : word.endsWith("s") && !word.endsWith("ss")
        ? word.slice(0, -1)
        : word;
const tokens = (text: string) =>
  new Set(
    text
      .split("_")
      .filter((w) => w.length > 1)
      .map(singular),
  );
/** The keys a column may point at, the likeliest first: by its name against each table's
 *  name and key's name (`customer_ref` → `dim_customers.cust_key`, `order_date` →
 *  `dim_dates.date_key`), then by a type it shares. `best` is set only when one key clearly
 *  wins. */
export function rankKeys(
  source: { table: string; column: string; type: string },
  keys: KeyOption[],
): { ranked: KeyOption[]; best: KeyOption | null } {
  const name = source.column.toLowerCase();
  const base = singular(name.replace(SUFFIX, ""));
  const words = tokens(name.replace(SUFFIX, ""));
  const score = (k: KeyOption) => {
    const column = k.column.toLowerCase();
    const table = singular(k.table.toLowerCase().replace(PREFIX, ""));
    let points = 0;
    if (column === name) points += 5;
    if (base === table) points += 4;
    if (base === singular(column.replace(SUFFIX, ""))) points += 3;
    // A word of the name that is the table's own (order_date → dates) counts most.
    if (words.has(table)) points += 2;
    for (const w of tokens(column.replace(SUFFIX, ""))) if (words.has(w)) points += 1;
    return points + (k.type === source.type ? 0.5 : 0);
  };
  const scored = keys
    .filter((k) => k.table !== source.table)
    .map((k) => ({ k, points: score(k) }))
    .sort((x, y) => y.points - x.points || x.k.ref.localeCompare(y.k.ref));
  const [first, second] = scored;
  const best =
    first && first.points >= 2 && (!second || first.points > second.points) ? first.k : null;
  return { ranked: scored.map((s) => s.k), best };
}

/** A foreign-key chooser on the column's own row: the likeliest key first, marked, then the
 *  other tables' keys; typing filters them and Enter takes the first. */
function FkPicker({
  source,
  value,
  keys,
  onPick,
}: {
  source: { table: string; column: string; type: string };
  value?: string;
  keys: KeyOption[];
  onPick: (ref: string | null) => void;
}) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const box = useRef<HTMLSpanElement>(null);
  const field = useRef<HTMLInputElement>(null);
  useEffect(() => {
    if (!open) return;
    field.current?.focus();
    const away = (e: PointerEvent) => {
      if (!box.current?.contains(e.target as globalThis.Node)) setOpen(false);
    };
    document.addEventListener("pointerdown", away);
    return () => document.removeEventListener("pointerdown", away);
  }, [open]);
  const { ranked, best } = rankKeys(source, keys);
  const needle = query.trim().toLowerCase();
  const shown = needle ? ranked.filter((k) => k.ref.toLowerCase().includes(needle)) : ranked;
  const pick = (ref: string | null) => {
    onPick(ref);
    setOpen(false);
    setQuery("");
  };
  const self = `${source.table}.${source.column}`;
  return (
    <span className="er-fk-box nodrag" ref={box}>
      <button
        type="button"
        className={`er-tag er-fk-pick${value ? " on" : ""}`}
        aria-label={value ? `Foreign key ${self} → ${value}` : `Foreign key of ${self}`}
        aria-haspopup="true"
        aria-expanded={open}
        title={value ? `Foreign key → ${value}` : "Set a foreign key"}
        onClick={() => setOpen(!open)}
      >
        FK
      </button>
      {open && (
        <span className="er-fk-list">
          <input
            ref={field}
            aria-label={`Find a key for ${self}`}
            placeholder="Find a key…"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Escape") {
                e.stopPropagation();
                setOpen(false);
              } else if (e.key === "Enter" && shown[0]) {
                e.preventDefault();
                pick(shown[0].ref);
              }
            }}
          />
          {shown.length === 0 && (
            <span className="er-type-note">
              {keys.some((k) => k.table !== source.table)
                ? "No key matches."
                : "No other table has a primary key yet. Set one with PK first."}
            </span>
          )}
          {shown.map((k) => (
            <button
              key={k.ref}
              type="button"
              aria-pressed={k.ref === value}
              className={k === best && !needle ? "best" : undefined}
              onClick={() => pick(k.ref)}
            >
              <span>
                {k.table}.<b>{k.column}</b>
              </span>
              {k === best && !needle ? (
                <small>Best match</small>
              ) : (
                <small>{k.type.toLowerCase()}</small>
              )}
            </button>
          ))}
          {value && (
            <button type="button" className="er-fk-none" onClick={() => pick(null)}>
              Remove foreign key
            </button>
          )}
        </span>
      )}
    </span>
  );
}

/** A type chooser: the type with its mark; a list of all of them, each with its mark. */
function TypePicker({
  value,
  onChange,
  label,
  compact = false,
}: { value: string; onChange: (type: string) => void; label: string; compact?: boolean }) {
  const [open, setOpen] = useState(false);
  const box = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    if (!open) return;
    const away = (e: PointerEvent) => {
      if (!box.current?.contains(e.target as globalThis.Node)) setOpen(false);
    };
    document.addEventListener("pointerdown", away);
    return () => document.removeEventListener("pointerdown", away);
  }, [open]);
  const close = (e: KeyboardEvent) => {
    if (e.key === "Escape" && open) {
      e.stopPropagation();
      setOpen(false);
    }
  };
  return (
    <span className={`er-type nodrag${compact ? " compact" : ""}`} ref={box}>
      <button
        type="button"
        className="er-type-button"
        aria-label={`${label}: ${value.toLowerCase()}`}
        aria-haspopup="true"
        aria-expanded={open}
        onClick={() => setOpen(!open)}
        onKeyDown={close}
      >
        <TypeGlyph type={value} />
        <span>{value.toLowerCase()}</span>
      </button>
      {open && (
        <span className="er-type-list">
          {TYPES.map((t) => (
            <button
              key={t}
              type="button"
              aria-pressed={t === value}
              onClick={() => {
                onChange(t);
                setOpen(false);
              }}
              onKeyDown={close}
            >
              <TypeGlyph type={t} />
              <span>{t.toLowerCase()}</span>
            </button>
          ))}
        </span>
      )}
    </span>
  );
}

/* ---------- The table card ---------- */

interface ColumnInspection {
  /** In a guided read-only diagram, inspect a column without entering edit mode. */
  onInspectColumn?: (table: string, column: string) => void;
  /** Fully qualified name, e.g. fact_order_items.order_id. */
  selectedColumn?: string;
}

interface Actions extends ColumnInspection {
  readOnly: boolean;
  renameTable: (from: string, to: string) => string | null;
  removeTable: (name: string) => void;
  addColumn: (table: string, column: Column) => string | null;
  updateColumn: (table: string, from: string, column: Column) => string | null;
  removeColumn: (table: string, column: string) => void;
  togglePk: (table: string, column: string) => void;
  removeEdge: (id: string) => void;
  /** Every primary key on the canvas, for the foreign-key chooser. */
  keys: KeyOption[];
  setRef: (table: string, column: string, ref: string | null) => void;
  fresh: string | null;
  clearFresh: () => void;
  focusColumns: string | null;
  clearFocusColumns: () => void;
}
const ActionsContext = createContext<Actions | null>(null);
const useActions = () => useContext(ActionsContext) as Actions;

type TableNodeData = { table: PlacedTable; status: "ok" | "partial" | null };

/** Focus a field a moment later: React Flow shows a node only once it is measured. */
const focusSoon = (
  field: { current: HTMLInputElement | HTMLButtonElement | null },
  select = false,
) =>
  window.setTimeout(() => {
    field.current?.focus();
    if (select && field.current instanceof HTMLInputElement) field.current.select();
  }, 60);

const onKey = (event: KeyboardEvent, done: () => void, cancel: () => void) => {
  if (event.key === "Enter") {
    event.preventDefault();
    done();
  } else if (event.key === "Escape") {
    event.stopPropagation();
    cancel();
  }
};

/** One table: drag it by its header; click a column's name to edit it (and to give it a
 *  foreign key); click its PK tag to make it the key; drag from its dot to a column in
 *  another table to make a foreign key. */
function TableNode({ data, selected }: NodeProps<Node<TableNodeData>>) {
  const { table, status } = data;
  const actions = useActions();
  const isFresh = actions.fresh === table.name;
  const [renaming, setRenaming] = useState(isFresh);
  const [name, setName] = useState(table.name);
  const [error, setError] = useState("");
  // `fresh`: the column was just added by "Add column", so Escape takes it away again.
  const [edit, setEdit] = useState<{
    from: string;
    name: string;
    ref: string;
    fresh?: boolean;
  } | null>(null);
  // The edit as it is now: a blur that follows Escape (or Enter) must not save it again.
  const editNow = useRef(edit);
  editNow.current = edit;
  const nameField = useRef<HTMLInputElement>(null);
  const editField = useRef<HTMLInputElement>(null);
  const addButton = useRef<HTMLButtonElement>(null);
  const focusAdd = () => focusSoon(addButton);
  // Each column has its own handles, named for the column: when the columns change, React
  // Flow must measure them again, or a key to a new or renamed column draws no line.
  const updateInternals = useUpdateNodeInternals();
  const handleIds = table.columns.map((c) => c.name).join("\n");
  // biome-ignore lint/correctness/useExhaustiveDependencies: handleIds is the trigger.
  useEffect(() => {
    updateInternals(table.name);
  }, [handleIds, table.name, updateInternals]);

  useEffect(() => {
    if (renaming) focusSoon(nameField, true);
  }, [renaming]);
  const wantsColumns = actions.focusColumns === table.name;
  useEffect(() => {
    if (wantsColumns) {
      focusSoon(addButton);
      actions.clearFocusColumns();
    }
  }, [wantsColumns, actions]);

  const stopRenaming = () => {
    setRenaming(false);
    setName(table.name);
    setError("");
    actions.clearFresh();
  };
  const finishRename = () => {
    const to = name.trim();
    const problem = to === table.name ? null : actions.renameTable(table.name, to);
    setError(problem ?? "");
    if (!problem) {
      setRenaming(false);
      if (isFresh && to === table.name) focusAdd();
      actions.clearFresh();
    }
  };
  /** "Add column": a new column at once, its name selected to be typed over. */
  const addBlank = () => {
    const taken = new Set(table.columns.map((c) => c.name));
    let n = 1;
    while (taken.has(`column_${n}`)) n += 1;
    const name = `column_${n}`;
    const problem = actions.addColumn(table.name, { name, type: "STRING" });
    setError(problem ?? "");
    if (!problem) {
      setEdit({ from: name, name, ref: "", fresh: true });
      focusSoon(editField, true);
    }
  };
  const cancelEdit = () => {
    const was = editNow.current;
    editNow.current = null;
    if (was?.fresh) actions.removeColumn(table.name, was.from);
    setEdit(null);
    if (was?.fresh) focusAdd();
  };
  const saveEdit = () => {
    const edit = editNow.current;
    if (!edit) return;
    const old = table.columns.find((c) => c.name === edit.from);
    if (!old) return setEdit(null);
    // "customer_id int": a type typed after the name sets the column's type too.
    const typed = edit.name.trim().includes(" ") ? parseColumn(edit.name) : null;
    if (typeof typed === "string") return setError(typed);
    const name = typed ? typed.name : edit.name.trim();
    if (!NAME.test(name)) return setError(NAME_RULE);
    const { ref: _ref, ...rest } = old;
    const problem = actions.updateColumn(table.name, edit.from, {
      ...rest,
      ...(typed ? { type: typed.type } : {}),
      name,
      ...(edit.ref ? { ref: edit.ref } : {}),
    });
    setError(problem ?? "");
    if (!problem) {
      editNow.current = null;
      setEdit(null);
      if (edit.fresh) focusSoon(addButton);
    }
  };

  return (
    <div className={`er-table${selected ? " selected" : ""}${status ? ` ${status}` : ""}`}>
      <div className="er-head">
        {renaming && !actions.readOnly ? (
          <input
            className="nodrag"
            aria-label="Table name"
            ref={nameField}
            value={name}
            maxLength={60}
            onChange={(e) => setName(e.target.value)}
            onBlur={finishRename}
            onKeyDown={(e) => onKey(e, finishRename, stopRenaming)}
          />
        ) : actions.readOnly ? (
          <span className="er-name">{table.name}</span>
        ) : (
          <button
            type="button"
            className="er-name nodrag"
            title="Rename"
            onClick={() => setRenaming(true)}
          >
            {table.name}
          </button>
        )}
        {!actions.readOnly && !renaming && (
          <button
            type="button"
            className="er-remove nodrag"
            aria-label={`Delete table ${table.name}`}
            title="Delete table"
            onClick={() => actions.removeTable(table.name)}
          >
            <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
              <path
                d="M4.5 4.5l7 7m0-7l-7 7"
                stroke="currentColor"
                strokeWidth="1.6"
                strokeLinecap="round"
              />
            </svg>
          </button>
        )}
      </div>
      {error && renaming && <p className="er-error">{error}</p>}
      <ul className="er-columns">
        {table.columns.map((c) => {
          const self = `${table.name}.${c.name}`;
          const editing = edit?.from === c.name;
          return (
            <li
              key={c.name}
              data-column={c.name}
              className={`${c.ref ? "fk" : ""}${editing ? " editing" : ""}`}
            >
              <Handle
                type="target"
                position={Position.Left}
                id={`t:${c.name}`}
                className="er-handle"
              />
              <span className="er-row">
                {actions.readOnly && actions.onInspectColumn ? (
                  <button
                    type="button"
                    className={`er-col-name er-inspect nodrag${actions.selectedColumn === self ? " is-selected" : ""}`}
                    aria-label={self}
                    aria-pressed={actions.selectedColumn === self}
                    title={self}
                    onClick={() => actions.onInspectColumn?.(table.name, c.name)}
                  >
                    {c.name}
                  </button>
                ) : actions.readOnly ? (
                  <span className="er-col-name">{c.name}</span>
                ) : editing ? (
                  // The name is edited where it stands: Enter or a click away keeps it.
                  <input
                    className="er-col-input nodrag"
                    aria-label="Column name"
                    ref={editField}
                    value={edit.name}
                    maxLength={80}
                    onChange={(e) => setEdit({ ...edit, name: e.target.value })}
                    onKeyDown={(e) => onKey(e, saveEdit, cancelEdit)}
                    onBlur={saveEdit}
                  />
                ) : (
                  <button
                    type="button"
                    className="er-col-name nodrag"
                    title="Rename column"
                    onClick={() => {
                      setEdit({ from: c.name, name: c.name, ref: c.ref ?? "" });
                      focusSoon(editField, true);
                    }}
                  >
                    {c.name}
                  </button>
                )}
                <button
                  type="button"
                  className={`er-tag er-pk nodrag${c.pk ? " on" : ""}`}
                  aria-pressed={!!c.pk}
                  aria-label={`Primary key ${self}`}
                  title={c.pk ? "Primary key (click to unset)" : "Set as primary key"}
                  disabled={actions.readOnly}
                  onClick={() => actions.togglePk(table.name, c.name)}
                >
                  PK
                </button>
                {actions.readOnly ? (
                  c.ref && (
                    <span className="er-tag er-fk" title={`Foreign key → ${c.ref}`}>
                      FK
                    </span>
                  )
                ) : (
                  <FkPicker
                    source={{ table: table.name, column: c.name, type: c.type }}
                    value={c.ref}
                    keys={actions.keys}
                    onPick={(ref) => actions.setRef(table.name, c.name, ref)}
                  />
                )}
                {actions.readOnly ? (
                  <span className="er-type compact">
                    <span className="er-type-button">
                      <TypeGlyph type={c.type} />
                      <span>{c.type.toLowerCase()}</span>
                    </span>
                  </span>
                ) : (
                  <TypePicker
                    compact
                    label={`Type of ${self}`}
                    value={c.type}
                    onChange={(type) => actions.updateColumn(table.name, c.name, { ...c, type })}
                  />
                )}
                {!actions.readOnly && (
                  <button
                    type="button"
                    className="er-col-remove nodrag"
                    aria-label={`Delete column ${self}`}
                    title="Delete column"
                    onMouseDown={(e) => e.preventDefault()}
                    onClick={() => {
                      setEdit(null);
                      actions.removeColumn(table.name, c.name);
                    }}
                  >
                    ×
                  </button>
                )}
              </span>
              <Handle
                type="source"
                position={Position.Right}
                id={`s:${c.name}`}
                className="er-handle"
              />
            </li>
          );
        })}
      </ul>
      {!actions.readOnly && (
        <button type="button" className="er-add-column nodrag" ref={addButton} onClick={addBlank}>
          + Add column
        </button>
      )}
      {error && !renaming && <p className="er-error">{error}</p>}
    </div>
  );
}

/** A foreign key: a stepped line from the key column to the column it refers to. When
 *  selected it carries the action that removes it. */
function KeyEdge(props: EdgeProps) {
  const actions = useActions();
  const [path, labelX, labelY] = getSmoothStepPath({ ...props, borderRadius: 10 });
  return (
    <>
      <BaseEdge id={props.id} path={path} markerEnd={props.markerEnd} style={props.style} />
      {props.selected && !actions.readOnly && (
        <EdgeLabelRenderer>
          <button
            type="button"
            className="er-edge-action nodrag nopan"
            style={{ transform: `translate(-50%, -50%) translate(${labelX}px, ${labelY}px)` }}
            onClick={() => actions.removeEdge(props.id)}
          >
            Remove link
          </button>
        </EdgeLabelRenderer>
      )}
    </>
  );
}

const nodeTypes = { table: TableNode };
const edgeTypes = { key: KeyEdge };

function toNode(
  t: PlacedTable,
  status: TableNodeData["status"],
  old?: Node<TableNodeData>,
): Node<TableNodeData> {
  return {
    ...old,
    id: t.name,
    type: "table",
    position: old?.position ?? { x: t.x ?? 0, y: t.y ?? 0 },
    data: { table: t, status },
    dragHandle: ".er-head",
  };
}

function edgesOf(tables: PlacedTable[], selected: string | null): Edge[] {
  const names = new Set(tables.map((t) => t.name));
  return tables.flatMap((t) =>
    t.columns
      .filter((c) => c.ref && names.has(refTable(c.ref)))
      .map((c) => {
        const id = `${t.name}.${c.name}`;
        return {
          id,
          source: t.name,
          sourceHandle: `s:${c.name}`,
          target: refTable(c.ref as string),
          targetHandle: `t:${refColumn(c.ref as string)}`,
          type: "key",
          selected: id === selected,
          markerEnd: { type: MarkerType.ArrowClosed, width: 14, height: 14 },
        };
      }),
  );
}

/** What the page's own toolbar can ask of the canvas. */
export interface CanvasApi {
  addTable: () => void;
  arrange: () => void;
  fitView: () => void;
}

interface CanvasProps extends ColumnInspection {
  tables: PlacedTable[];
  onChange?: (tables: PlacedTable[], message?: string) => void;
  status?: Map<string, "ok" | "partial">;
  readOnly?: boolean;
  fitOnMeasure?: boolean;
  /** Filled with the canvas's actions, for a toolbar outside it. */
  api?: MutableRefObject<CanvasApi | null>;
}

function Canvas({
  tables,
  onChange = () => {},
  status,
  readOnly = false,
  fitOnMeasure = false,
  onInspectColumn,
  selectedColumn,
  api,
}: CanvasProps) {
  const flow = useReactFlow();
  const nodesMeasured = useNodesInitialized();
  // A guided diagram can shrink when its inspector opens or the divider moves.
  const paneSize = useStore((state) => (fitOnMeasure ? `${state.width}x${state.height}` : ""));
  const fittedSize = useRef("");
  useEffect(() => {
    if (!nodesMeasured || !paneSize || fittedSize.current === paneSize) return;
    fittedSize.current = paneSize;
    void flow.fitView({ padding: 0.1, maxZoom: 1 });
  }, [paneSize, nodesMeasured, flow]);
  // Each canvas its own id: React Flow names its background patterns by it, and a second
  // canvas (the reference schema, folded away) would otherwise lend its hidden pattern.
  const flowId = `er-${useId().replace(/:/g, "")}`;
  const [nodes, setNodes] = useState<Node<TableNodeData>[]>([]);
  const [selectedEdge, setSelectedEdge] = useState<string | null>(null);
  const [fresh, setFresh] = useState<string | null>(null);
  const [focusColumns, setFocusColumns] = useState<string | null>(null);

  // The tables are the record; nodes follow them, keeping what React Flow measured.
  useEffect(() => {
    setNodes((prev) =>
      tables.map((t) =>
        toNode(
          t,
          status?.get(t.name) ?? null,
          prev.find((n) => n.id === t.name),
        ),
      ),
    );
  }, [tables, status]);

  const edges = useMemo(() => edgesOf(tables, selectedEdge), [tables, selectedEdge]);
  const has = (name: string, except?: string) =>
    tables.some((t) => t.name.toLowerCase() === name.toLowerCase() && t.name !== except);

  /** Where the nodes are now, written back to the tables. */
  const placed = (list: PlacedTable[]) =>
    list.map((t) => {
      const node = nodes.find((n) => n.id === t.name);
      return node ? { ...t, x: Math.round(node.position.x), y: Math.round(node.position.y) } : t;
    });

  function removeEdge(id: string) {
    const dot = id.indexOf(".");
    const table = id.slice(0, dot);
    const column = id.slice(dot + 1);
    onChange(
      placed(tables).map((t) =>
        t.name !== table
          ? t
          : { ...t, columns: t.columns.map((c) => (c.name === column ? withoutRef(c) : c)) },
      ),
      `Removed foreign key ${id}.`,
    );
    setSelectedEdge(null);
  }

  const actions: Actions = {
    readOnly,
    onInspectColumn,
    selectedColumn,
    keys: tables.flatMap((t) =>
      t.columns
        .filter((c) => c.pk)
        .map((c) => ({ ref: `${t.name}.${c.name}`, table: t.name, column: c.name, type: c.type })),
    ),
    setRef(table, column, ref) {
      if (!ref) return removeEdge(`${table}.${column}`);
      const dot = ref.indexOf(".");
      connect({
        source: table,
        sourceHandle: `s:${column}`,
        target: ref.slice(0, dot),
        targetHandle: `t:${ref.slice(dot + 1)}`,
      });
    },
    fresh,
    clearFresh: () => setFresh(null),
    focusColumns,
    clearFocusColumns: () => setFocusColumns(null),
    removeEdge,
    renameTable(from, to) {
      if (!NAME.test(to)) return NAME_RULE;
      if (has(to, from)) return "A table with this name exists.";
      // A table just added goes on to its first column once named.
      if (fresh === from) setFocusColumns(to);
      onChange(
        placed(tables).map((t) => ({
          ...t,
          name: t.name === from ? to : t.name,
          columns: t.columns.map((c) =>
            c.ref && refTable(c.ref) === from ? { ...c, ref: `${to}.${refColumn(c.ref)}` } : c,
          ),
        })),
        `Renamed the table to ${to}.`,
      );
      return null;
    },
    removeTable(name) {
      onChange(
        placed(tables)
          .filter((t) => t.name !== name)
          .map((t) => ({
            ...t,
            columns: t.columns.map((c) => (c.ref && refTable(c.ref) === name ? withoutRef(c) : c)),
          })),
        `Deleted table ${name}.`,
      );
    },
    addColumn(table, column) {
      const target = tables.find((t) => t.name === table);
      if (target?.columns.some((c) => c.name.toLowerCase() === column.name.toLowerCase()))
        return "This table already has that column.";
      // A column named for another table's key is its foreign key.
      const ref = column.ref || column.pk ? undefined : keyFor(tables, table, column.name);
      const added = ref ? { ...column, ref } : column;
      onChange(
        placed(tables).map((t) =>
          t.name === table ? { ...t, columns: [...t.columns, added] } : t,
        ),
        ref ? `Added ${table}.${column.name}, linked → ${ref}.` : `Added ${table}.${column.name}.`,
      );
      return null;
    },
    updateColumn(table, from, column) {
      const target = tables.find((t) => t.name === table);
      if (
        target?.columns.some(
          (c) => c.name !== from && c.name.toLowerCase() === column.name.toLowerCase(),
        )
      )
        return "This table already has that column.";
      // Renamed for another table's key: it becomes that key's foreign key.
      const ref =
        column.name !== from && !column.ref && !column.pk
          ? keyFor(tables, table, column.name)
          : undefined;
      const updated = ref ? { ...column, ref } : column;
      onChange(
        placed(tables).map((t) => ({
          ...t,
          columns: t.columns.map((c) => {
            if (t.name === table && c.name === from) return updated;
            // Keys that pointed at the renamed column follow it.
            return c.ref === `${table}.${from}` ? { ...c, ref: `${table}.${column.name}` } : c;
          }),
        })),
        ref ? `Linked ${table}.${column.name} → ${ref}.` : undefined,
      );
      return null;
    },
    removeColumn(table, column) {
      onChange(
        placed(tables).map((t) => ({
          ...t,
          columns: t.columns
            .filter((c) => !(t.name === table && c.name === column))
            .map((c) => (c.ref === `${table}.${column}` ? withoutRef(c) : c)),
        })),
        `Deleted ${table}.${column}.`,
      );
    },
    togglePk(table, column) {
      const on = !tables.find((t) => t.name === table)?.columns.find((c) => c.name === column)?.pk;
      let next = placed(tables).map((t) =>
        t.name !== table
          ? t
          : {
              ...t,
              columns: t.columns.map((c) =>
                c.name !== column ? c : on ? withoutRef({ ...c, pk: true }) : withoutPk(c),
              ),
            },
      );
      // A new key: columns elsewhere named for it point at it.
      const linked: string[] = [];
      if (on) {
        next = next.map((t) => ({
          ...t,
          columns: t.columns.map((c) => {
            if (c.ref || c.pk || t.name === table) return c;
            const ref = keyFor(next, t.name, c.name);
            if (ref !== `${table}.${column}`) return c;
            linked.push(`${t.name}.${c.name}`);
            return { ...c, ref };
          }),
        }));
      }
      onChange(
        next,
        linked.length ? `Linked ${linked.join(", ")} → ${table}.${column}.` : undefined,
      );
    },
  };

  function addTable(at?: { x: number; y: number }) {
    let n = tables.length + 1;
    while (has(`table_${n}`)) n++;
    const name = `table_${n}`;
    const first = tables.length === 0;
    const box = document.querySelector(".mw-canvas .er-canvas")?.getBoundingClientRect();
    const where =
      at ??
      (first
        ? { x: 0, y: 0 }
        : flow.screenToFlowPosition({
            x: (box?.left ?? 0) + (box?.width ?? 600) / 2 - WIDTH / 2,
            y: (box?.top ?? 0) + 80,
          }));
    onChange(
      [...placed(tables), { name, columns: [], x: Math.round(where.x), y: Math.round(where.y) }],
      `Added table ${name}. Type its name.`,
    );
    setFresh(name);
    if (first && !at) window.setTimeout(() => flow.setCenter(WIDTH / 2, 80, { zoom: 1 }), 30);
  }

  function fitView() {
    void flow.fitView({ padding: 0.15, maxZoom: 1, duration: 250 });
  }

  function arrange() {
    const next = layout(tables, true);
    onChange(next);
    // Guided diagrams may have no external position store. In that case the
    // canvas itself must apply the new layout rather than wait for a prop change.
    if (readOnly && onInspectColumn) {
      setNodes(next.map((t) => toNode(t, status?.get(t.name) ?? null)));
    } else {
      setNodes([]);
    }
    window.setTimeout(fitView, 50);
  }

  if (api) api.current = { addTable: () => addTable(), arrange, fitView };

  /** A drag that ends off a dot still connects: on a column row, to that column; anywhere
   *  else on a table, to its primary key. */
  function connectEnd(event: MouseEvent | TouchEvent, state: FinalConnectionState) {
    if (readOnly || state.isValid || !state.fromNode || !state.fromHandle?.id) return;
    const point = "changedTouches" in event ? event.changedTouches[0] : event;
    if (!point) return;
    const under = document.elementFromPoint(point.clientX, point.clientY);
    const target = under?.closest(".react-flow__node")?.getAttribute("data-id");
    if (!target) return;
    const column =
      under?.closest("[data-column]")?.getAttribute("data-column") ??
      tables.find((t) => t.name === target)?.columns.find((c) => c.pk)?.name;
    if (!column) {
      onChange(placed(tables), `Table ${target} has no PK column: drop on the column to link to.`);
      return;
    }
    connect({
      source: state.fromNode.id,
      sourceHandle: `s:${state.fromHandle.id.slice(2)}`,
      target,
      targetHandle: `t:${column}`,
    });
  }

  function connect(c: Connection) {
    // The column dragged from becomes the foreign key; the one dropped on is what it refers to.
    const from = c.sourceHandle?.slice(2);
    const to = c.targetHandle?.slice(2);
    if (!from || !to || (c.source === c.target && from === to)) return;
    onChange(
      placed(tables).map((t) =>
        t.name !== c.source
          ? t
          : {
              ...t,
              columns: t.columns.map((col) =>
                col.name === from ? { ...col, ref: `${c.target}.${to}` } : col,
              ),
            },
      ),
      `Linked ${c.source}.${from} → ${c.target}.${to}.`,
    );
  }

  function onNodesChange(changes: NodeChange<Node<TableNodeData>>[]) {
    const removed = changes.filter((c) => c.type === "remove").map((c) => c.id);
    if (removed.length && !readOnly) {
      for (const id of removed) actions.removeTable(id);
      return;
    }
    setNodes((ns) => applyNodeChanges(changes, ns));
    const dropped = changes.some((c) => c.type === "position" && c.dragging === false);
    if (dropped && (!readOnly || onInspectColumn)) {
      const next = applyNodeChanges(changes, nodes);
      onChange(
        tables.map((t) => {
          const node = next.find((n) => n.id === t.name);
          return node
            ? { ...t, x: Math.round(node.position.x), y: Math.round(node.position.y) }
            : t;
        }),
      );
    }
  }

  function onEdgesChange(changes: EdgeChange[]) {
    for (const c of changes) {
      if (c.type === "select") setSelectedEdge(c.selected ? c.id : null);
      if (c.type === "remove" && !readOnly) removeEdge(c.id);
    }
  }

  return (
    <ActionsContext.Provider value={actions}>
      <div
        className="er-canvas"
        onDoubleClick={(e) => {
          if (readOnly || !(e.target as Element).classList.contains("react-flow__pane")) return;
          const p = flow.screenToFlowPosition({ x: e.clientX, y: e.clientY });
          addTable({ x: p.x - WIDTH / 2, y: p.y - 20 });
        }}
      >
        <ReactFlow
          id={flowId}
          nodes={nodes}
          edges={edges}
          nodeTypes={nodeTypes}
          edgeTypes={edgeTypes}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          onConnect={readOnly ? undefined : connect}
          onConnectEnd={readOnly ? undefined : connectEnd}
          connectionRadius={36}
          connectionMode={ConnectionMode.Loose}
          nodesConnectable={false}
          nodesDraggable
          elementsSelectable
          zoomOnDoubleClick={false}
          deleteKeyCode={readOnly ? null : ["Delete", "Backspace"]}
          fitView
          fitViewOptions={{ padding: 0.2, maxZoom: 1 }}
          minZoom={fitOnMeasure ? 0.15 : 0.3}
          maxZoom={1.6}
          proOptions={{ hideAttribution: true }}
        >
          {/* The chalkboard's ruling (the Practice board's 68px cells), a finer one inside. */}
          <Background
            id="er-grid-minor"
            className="er-grid-minor"
            variant={BackgroundVariant.Lines}
            gap={17}
            lineWidth={0.5}
          />
          <Background
            id="er-grid-major"
            className="er-grid-major"
            variant={BackgroundVariant.Lines}
            gap={68}
            lineWidth={1}
          />
          <Controls showInteractive={false} position="bottom-left" />
        </ReactFlow>

        {tables.length === 0 && !readOnly && (
          <div className="er-empty">
            <p>
              Each table is a card. Add columns and pick their types on the card; click <b>PK</b> to
              set the primary key; name a column like another table's key, or pick its <b>FK</b>, to
              link it.
            </p>
            <button type="button" className="er-small primary big" onClick={() => addTable()}>
              Add table
            </button>
          </div>
        )}
      </div>
    </ActionsContext.Provider>
  );
}

function withoutRef(c: Column): Column {
  const { ref: _ref, ...rest } = c;
  return rest;
}
function withoutPk(c: Column): Column {
  const { pk: _pk, ...rest } = c;
  return rest;
}

/** The diagram editor for a schema (or a read-only view of one). */
export function SchemaCanvas(props: CanvasProps) {
  return (
    <ReactFlowProvider>
      <Canvas {...props} />
    </ReactFlowProvider>
  );
}
