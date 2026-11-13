"""Conservative PostgreSQL query compiler. Defense in depth, not a replacement for ACLs.

Only a supported read-query AST is rendered and sent to PostgreSQL. Never execute the
original SQL after a partial/failed parse, and never use a SQL regex as an authority.
"""

import sqlglot
from sqlglot import exp
from sqlglot.errors import ErrorLevel, ParseError, SqlglotError, TokenError
from sqlglot.optimizer.scope import traverse_scope

TABLES = frozenset(
    {
        "customers",
        "stores",
        "employees",
        "categories",
        "products",
        "vendors",
        "product_vendors",
        "orders",
        "order_items",
        "payments",
    }
)
NODES = frozenset(
    {
        "Select",
        "Subquery",
        "From",
        "Table",
        "TableAlias",
        "Identifier",
        "Column",
        "Star",
        "Literal",
        "Alias",
        "Join",
        "Where",
        "Group",
        "Having",
        "Order",
        "Ordered",
        "Limit",
        "Offset",
        "With",
        "CTE",
        "Window",
        "WindowSpec",
        "Filter",
        "Distinct",
        "Union",
        "Intersect",
        "Except",
        "Paren",
        "And",
        "Or",
        "Not",
        "EQ",
        "NEQ",
        "GT",
        "GTE",
        "LT",
        "LTE",
        "Add",
        "Sub",
        "Mul",
        "Div",
        "Mod",
        "Neg",
        "Between",
        "In",
        "Is",
        "Like",
        "ILike",
        "Exists",
        "Null",
        "Boolean",
        "DataType",
        "DataTypeParam",
        "Interval",
        "Var",
        "Tuple",
        "Values",
        "DPipe",
        "AtTimeZone",
        "Case",
        "If",
    }
)
FUNCTIONS = frozenset(
    {
        "EXISTS",
        "SUM",
        "AVG",
        "MIN",
        "MAX",
        "COUNT",
        "ABS",
        "ROUND",
        "FLOOR",
        "CEIL",
        "LOWER",
        "UPPER",
        "TRIM",
        "LTRIM",
        "RTRIM",
        "SUBSTRING",
        "CONCAT",
        "REPLACE",
        "LENGTH",
        "CHAR_LENGTH",
        "COALESCE",
        "NULLIF",
        "CASE",
        "IF",
        "CAST",
        "EXTRACT",
        "TIMESTAMP_TRUNC",
        "DATE_TRUNC",
        "ROW_NUMBER",
        "RANK",
        "DENSE_RANK",
        "LAG",
        "LEAD",
        "FIRST_VALUE",
        "LAST_VALUE",
        "NTH_VALUE",
        "CURRENT_DATE",
        "CURRENT_TIMESTAMP",
        "CURRENT_USER",
    }
)
TYPES = frozenset(
    {
        "INT",
        "BIGINT",
        "SMALLINT",
        "DECIMAL",
        "DOUBLE",
        "FLOAT",
        "BOOLEAN",
        "TEXT",
        "VARCHAR",
        "CHAR",
        "DATE",
        "TIMESTAMP",
        "TIMESTAMPTZ",
        "INTERVAL",
    }
)
PARTS = frozenset(
    {
        "DAY",
        "MONTH",
        "YEAR",
        "DOW",
        "QUARTER",
        "HOUR",
        "MINUTE",
        "SECOND",
        "EPOCH",
        "WEEK",
        "ISOYEAR",
        "ISODOW",
        "TIMEZONE",
    }
)


class QueryRejected(ValueError):
    """`kind`: "sql" the learner's own SQL is wrong (syntax, not a SELECT, several statements);
    "unsupported" valid SQL the learning runner does not allow; "system" the analyser itself
    failed. The UI words each differently, so a learner is never blamed for a system fault."""

    def __init__(self, message, kind="unsupported", hint=""):
        super().__init__(message)
        self.kind, self.hint = kind, hint


def compile_query(sql: str, allowed_tables: set[str]) -> str:
    if not sql.strip() or len(sql.encode()) > 16_384:
        raise QueryRejected(
            "The SQL must not be empty and must stay under 16 KiB.",
            "sql",
            "Type a SELECT query in the editor and run it again.",
        )
    try:
        statements = sqlglot.parse(sql, read="postgres", error_level=ErrorLevel.RAISE)
        if len(statements) != 1 or not isinstance(statements[0], (exp.Select, exp.SetOperation)):
            raise QueryRejected(
                "Only one SELECT that reads data is supported.",
                "sql",
                "The practice takes one SELECT. Remove the other statements "
                "(INSERT, UPDATE, DELETE...) or the second statement after a semicolon.",
            )
        tree = statements[0]
        nodes = list(tree.walk())
        if len(nodes) > 1000:
            raise QueryRejected("The query is too complex for the practice runner.")
        for node in nodes:
            if node.depth > 64:
                raise QueryRejected("The query is nested too deeply.")
            if isinstance(node, exp.Func) and not isinstance(node, exp.Connector):
                name = node.name.upper() if isinstance(node, exp.Anonymous) else node.sql_name()
                if name not in FUNCTIONS:
                    raise QueryRejected(f"Function not supported yet: {name}.")
            elif type(node).__name__ not in NODES:
                raise QueryRejected(f"SQL construct not supported yet: {type(node).__name__}.")
            if isinstance(node, exp.With) and node.args.get("recursive"):
                raise QueryRejected("Recursive CTEs are not supported in read-only runner v1.")
            if isinstance(node, exp.Replace):
                pattern, replacement = node.args.get("expression"), node.args.get("replacement")
                if (
                    not isinstance(node.this, (exp.Column, exp.Literal))
                    or not isinstance(pattern, exp.Literal)
                    or not isinstance(replacement, exp.Literal)
                    or not pattern.is_string
                    or not replacement.is_string
                    or len(replacement.this) > 256
                ):
                    raise QueryRejected(
                        "REPLACE supports only a column or literal and a small fixed pattern."
                    )
            if isinstance(node, exp.Table):
                if not isinstance(node.this, exp.Identifier) or node.catalog:
                    raise QueryRejected("Tables outside the dataset are not supported.")
                db = node.args.get("db")
                if db:
                    schema = db.name if db.quoted else db.name.lower()
                    name = node.name if node.this.quoted else node.name.lower()
                    if schema != "sales_orders_v1" or name not in TABLES & allowed_tables:
                        raise QueryRejected(
                            "Schema-qualified tables are not allowed in this exercise.",
                            "sql",
                            "This exercise uses only the tables: "
                            f"{', '.join(sorted(allowed_tables))}.",
                        )
            if isinstance(node, exp.Var) and node.name.upper() not in PARTS:
                raise QueryRejected("This part of SQL is not on the allowlist.")
            if isinstance(node, exp.DataType) and node.this.name not in TYPES:
                raise QueryRejected("This data type is not supported yet.")
        for scope in traverse_scope(tree):
            for source in scope.sources.values():
                if not isinstance(source, exp.Table):
                    continue  # Resolved CTE/derived-table scope, not a physical table.
                if not isinstance(source.this, exp.Identifier) or source.catalog:
                    raise QueryRejected("Tables outside the dataset are not supported.")
                name = source.name if source.this.quoted else source.name.lower()
                db = source.args.get("db")
                schema = (db.name if db.quoted else db.name.lower()) if db else "sales_orders_v1"
                if schema != "sales_orders_v1" or name not in TABLES & allowed_tables:
                    raise QueryRejected(
                        f"Table “{name}” is not used in this exercise.",
                        "sql",
                        f"This exercise uses only the tables: {', '.join(sorted(allowed_tables))}. "
                        "Check the table name after FROM.",
                    )
                # Resolve physical tables explicitly. CTE names/aliases stay unchanged.
                source.set("this", exp.to_identifier(name, quoted=True))
                source.set("db", exp.to_identifier("sales_orders_v1", quoted=True))
        # Re-render a fully validated tree, never pass original text to PostgreSQL.
        return tree.sql(dialect="postgres", unsupported_level=ErrorLevel.RAISE, comments=False)
    except ParseError as error:
        raise _syntax_error(error) from None
    except TokenError:
        raise QueryRejected(
            "A quote or a bracket in the query is not closed.",
            "sql",
            "Check that every single quote ' and every bracket ( ) has its closing one.",
        ) from None
    except (SqlglotError, RecursionError, ValueError) as error:
        if isinstance(error, QueryRejected):
            raise
        raise QueryRejected(
            "The system's SQL parser could not read this query.",
            "system",
            "This may be a limit of the system, not necessarily your mistake. "
            "Try a simpler query; if it still fails, tell the administrator.",
        ) from None


def _syntax_error(error: ParseError) -> QueryRejected:
    first = (error.errors or [{}])[0]
    where = ""
    if first.get("line") and first.get("col"):
        where = f" (line {first['line']}, column {first['col']}"
        near = str(first.get("highlight") or "").strip()
        where += f", near “{near}”)" if near else ")"
    return QueryRejected(
        f"SQL syntax error{where}.",
        "sql",
        "Check in order: SELECT lists columns (separated by commas, with no extra comma "
        "before FROM), FROM names a table, WHERE comes after FROM, "
        "and every bracket and quote is closed.",
    )
