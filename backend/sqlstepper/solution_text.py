"""The explanation shown with an exercise's answer: what the reference query does, clause by
clause in the order the database runs them. Read from the query's tree, never guessed."""

from typing import Any

import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError

from sqlstepper.i18n import t
from sqlstepper.meaning import query_meaning


def _sql(node: exp.Expression) -> str:
    return f"`{node.sql(dialect='postgres')}`"


def _names(nodes: list[exp.Expression]) -> str:
    return ", ".join(_sql(n) for n in nodes)


def _select_text(select: exp.Select) -> str:
    items = []
    for item in select.expressions:
        if isinstance(item, exp.Star):
            items.append(t("tất cả các cột", "every column"))
        elif isinstance(item, exp.Alias):
            items.append(
                t(
                    f"{_sql(item.this)} đặt tên là `{item.alias}`",
                    f"{_sql(item.this)} named `{item.alias}`",
                )
            )
        else:
            items.append(_sql(item))
    text = t("Hiện ", "Shows ") + ", ".join(items)
    if select.args.get("distinct"):
        text += t(
            ", rồi bỏ các dòng trùng nhau (DISTINCT)", ", then drops duplicate rows (DISTINCT)"
        )
    return text + "."


def _order_text(order: exp.Order) -> str:
    keys = []
    for key in order.expressions:
        desc = key.args.get("desc")
        way = t("giảm dần", "descending") if desc else t("tăng dần", "ascending")
        part = f"{_sql(key.this)} {way}"
        nulls_first = key.args.get("nulls_first")
        if nulls_first is not None and nulls_first != bool(key.args.get("desc")):
            part += ", NULL " + (t("lên đầu", "first") if nulls_first else t("xuống cuối", "last"))
        keys.append(part)
    return t("Sắp xếp theo ", "Sorts by ") + t(", rồi theo ", ", then by ").join(keys) + "."


def explain(sql: str) -> dict[str, Any] | None:
    """{summary, steps: [{clause, text}]} for a single SELECT; None for any other shape."""
    try:
        tree = sqlglot.parse_one(sql, read="postgres")
    except SqlglotError:
        return None
    if not isinstance(tree, exp.Select):
        return None
    steps: list[dict[str, str]] = []
    from_ = tree.args.get("from_") or tree.args.get("from")
    if from_ is not None:
        table = _sql(from_.this)
        steps.append(
            {
                "clause": "FROM",
                "text": t(f"Đọc các dòng của bảng {table}.", f"Reads the rows of {table}."),
            }
        )
    for join in tree.args.get("joins") or []:
        side = (join.side or "").upper()
        kind = f"{side} JOIN".strip() if side else "JOIN"
        on = join.args.get("on")
        other = _sql(join.this)
        text = t(f"Ghép với bảng {other}", f"Joins {other}") + (
            t(f" khi {_sql(on)}", f" where {_sql(on)}") if on else ""
        )
        if side == "LEFT":
            text += t(
                "; dòng bên trái không khớp vẫn được giữ, cột bên phải là NULL",
                "; a left row with no match is kept, with NULL in the right columns",
            )
        steps.append({"clause": kind, "text": text + "."})
    where = tree.args.get("where")
    if where is not None:
        test = _sql(where.this)
        steps.append(
            {
                "clause": "WHERE",
                "text": t(f"Chỉ giữ những dòng mà {test}.", f"Keeps only the rows where {test}."),
            }
        )
    group = tree.args.get("group")
    if group is not None:
        steps.append(
            {
                "clause": "GROUP BY",
                "text": t(
                    f"Gom các dòng có cùng {_names(group.expressions)} thành một nhóm.",
                    f"Groups the rows that share {_names(group.expressions)}.",
                ),
            }
        )
    having = tree.args.get("having")
    if having is not None:
        test = _sql(having.this)
        steps.append(
            {
                "clause": "HAVING",
                "text": t(f"Chỉ giữ những nhóm mà {test}.", f"Keeps only the groups where {test}."),
            }
        )
    steps.append({"clause": "SELECT", "text": _select_text(tree)})
    order = tree.args.get("order")
    if order is not None:
        steps.append({"clause": "ORDER BY", "text": _order_text(order)})
    limit, offset = tree.args.get("limit"), tree.args.get("offset")
    if offset is not None:
        steps.append(
            {
                "clause": "OFFSET",
                "text": t(
                    f"Bỏ qua {_sql(offset.expression)} dòng đầu tiên.",
                    f"Skips the first {_sql(offset.expression)} rows.",
                ),
            }
        )
    if limit is not None:
        n = _sql(limit.expression)
        steps.append({"clause": "LIMIT", "text": t(f"Chỉ lấy {n} dòng.", f"Takes only {n} rows.")})
    meaning = query_meaning(sql)
    return {"summary": meaning["summary"] if meaning else None, "steps": steps}
