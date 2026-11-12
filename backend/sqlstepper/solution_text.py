"""The explanation shown with an exercise's answer: what the reference query does, clause by
clause in the order the database runs them. Read from the query's tree, never guessed."""

from typing import Any

import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError

from sqlstepper.meaning import query_meaning


def _sql(node: exp.Expression) -> str:
    return f"`{node.sql(dialect='postgres')}`"


def _names(nodes: list[exp.Expression]) -> str:
    return ", ".join(_sql(n) for n in nodes)


def _select_text(select: exp.Select) -> str:
    items = []
    for item in select.expressions:
        if isinstance(item, exp.Star):
            items.append("tất cả các cột")
        elif isinstance(item, exp.Alias):
            items.append(f"{_sql(item.this)} đặt tên là `{item.alias}`")
        else:
            items.append(_sql(item))
    text = "Hiện " + ", ".join(items)
    if select.args.get("distinct"):
        text += ", rồi bỏ các dòng trùng nhau (DISTINCT)"
    return text + "."


def _order_text(order: exp.Order) -> str:
    keys = []
    for key in order.expressions:
        part = f"{_sql(key.this)} {'giảm dần' if key.args.get('desc') else 'tăng dần'}"
        nulls_first = key.args.get("nulls_first")
        if nulls_first is not None and nulls_first != bool(key.args.get("desc")):
            part += ", NULL " + ("lên đầu" if nulls_first else "xuống cuối")
        keys.append(part)
    return "Sắp xếp theo " + ", rồi theo ".join(keys) + "."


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
        steps.append({"clause": "FROM", "text": f"Đọc các dòng của bảng {_sql(from_.this)}."})
    for join in tree.args.get("joins") or []:
        side = (join.side or "").upper()
        kind = f"{side} JOIN".strip() if side else "JOIN"
        on = join.args.get("on")
        text = f"Ghép với bảng {_sql(join.this)}" + (f" khi {_sql(on)}" if on else "")
        if side == "LEFT":
            text += "; dòng bên trái không khớp vẫn được giữ, cột bên phải là NULL"
        steps.append({"clause": kind, "text": text + "."})
    where = tree.args.get("where")
    if where is not None:
        steps.append({"clause": "WHERE", "text": f"Chỉ giữ những dòng mà {_sql(where.this)}."})
    group = tree.args.get("group")
    if group is not None:
        steps.append(
            {
                "clause": "GROUP BY",
                "text": f"Gom các dòng có cùng {_names(group.expressions)} thành một nhóm.",
            }
        )
    having = tree.args.get("having")
    if having is not None:
        steps.append({"clause": "HAVING", "text": f"Chỉ giữ những nhóm mà {_sql(having.this)}."})
    steps.append({"clause": "SELECT", "text": _select_text(tree)})
    order = tree.args.get("order")
    if order is not None:
        steps.append({"clause": "ORDER BY", "text": _order_text(order)})
    limit, offset = tree.args.get("limit"), tree.args.get("offset")
    if offset is not None:
        steps.append(
            {"clause": "OFFSET", "text": f"Bỏ qua {_sql(offset.expression)} dòng đầu tiên."}
        )
    if limit is not None:
        steps.append({"clause": "LIMIT", "text": f"Chỉ lấy {_sql(limit.expression)} dòng."})
    meaning = query_meaning(sql)
    return {"summary": meaning["summary"] if meaning else None, "steps": steps}
