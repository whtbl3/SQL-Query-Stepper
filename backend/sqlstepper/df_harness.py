"""Runs a learner's pandas or PySpark answer inside the Python sandbox (2026-11-26).

This file is the sandbox's main.py, not imported by the server. It reads one JSON job from
stdin: {"engine", "site", "code", "datasets": [{tables}, ...]}, runs the code once per data
set in a fresh namespace where every table is a DataFrame under its own name, and prints,
after a marker line, one JSON list: per data set {"columns", "rows", "stdout"} or
{"error", "line"}. The learner's prints go to a buffer, so they cannot fake the output.
PySpark is the real PySpark client (Spark Connect) talking to LakeSail's Sail, a Rust engine
started inside this process on the sandbox's own loopback (2026-12-02; sqlframe before).
"""

import contextlib
import datetime as dt
import decimal
import io
import json
import math
import sys
import traceback

MARKER = "\x00chalkline-result\x00"
MAX_ROWS = 200
MAX_STDOUT = 4000
INTS = {"BIGINT", "INTEGER", "INT", "SMALLINT", "HUGEINT"}
FLOATS = {"DOUBLE", "DECIMAL", "NUMERIC", "FLOAT", "REAL"}
TIMES = {"DATE", "TIMESTAMP"}


def kind_of(text):
    return text.upper().split("(")[0].strip()


def plain(value):
    """One value as JSON, whatever numpy, pandas or Spark handed back."""
    if value is None:
        return None
    if type(value).__name__ in ("NAType", "NaTType"):
        return None
    if hasattr(value, "item") and not isinstance(value, (str, bytes)):  # numpy scalar
        with contextlib.suppress(Exception):
            value = value.item()
    if hasattr(value, "to_pydatetime"):  # pandas Timestamp
        value = value.to_pydatetime()
    if hasattr(value, "to_pytimedelta"):
        value = value.to_pytimedelta()
    if isinstance(value, bool):
        return value
    if isinstance(value, int):
        return value
    if isinstance(value, decimal.Decimal):
        value = float(value)
    if isinstance(value, float):
        return None if math.isnan(value) else value if math.isfinite(value) else str(value)
    if isinstance(value, dt.datetime):
        if value.tzinfo is not None:
            value = value.astimezone(dt.UTC).replace(tzinfo=None)
        return value.isoformat(sep=" ")
    if isinstance(value, (dt.date, dt.time)):
        return value.isoformat()
    if isinstance(value, dt.timedelta):
        return str(value)
    if isinstance(value, str):
        return value
    return str(value)


def pandas_tables(tables):
    import pandas as pd

    found = {}
    for name, table in tables.items():
        names = [column for column, _ in table["columns"]]
        frame = pd.DataFrame(table["rows"], columns=names)
        for index, (column, kind) in enumerate(table["columns"]):
            kind = kind_of(kind)
            values = [row[index] for row in table["rows"]]
            if kind in TIMES:
                frame[column] = pd.to_datetime(frame[column])
            elif kind in INTS:
                # Plain int64 as most answers expect; nullable Int64 only when NULLs exist.
                has_null = any(value is None for value in values)
                frame[column] = frame[column].astype("Int64" if has_null else "int64")
            elif kind in FLOATS:
                frame[column] = frame[column].astype("float64")
            elif kind == "BOOLEAN":
                has_null = any(value is None for value in values)
                frame[column] = frame[column].astype("boolean" if has_null else "bool")
        found[name] = frame
    return found


def pandas_result(result):
    import pandas as pd

    if isinstance(result, pd.Series):
        result = result.to_frame(name=result.name if result.name is not None else "value")
    if not isinstance(result, pd.DataFrame):
        raise TypeError(f"Return a pandas DataFrame, not {type(result).__name__}")
    # A named or multi-level index is data (groupby keys); a plain row index is not.
    if isinstance(result.index, pd.MultiIndex) or result.index.name is not None:
        result = result.reset_index()
    columns = [str(column) for column in result.columns]
    rows = [
        [plain(value) for value in row]
        for row in result.head(MAX_ROWS + 1).itertuples(index=False, name=None)
    ]
    return columns, rows


_server = None
SPARK_TYPES = {
    "BIGINT": "bigint",
    "HUGEINT": "bigint",
    "INTEGER": "int",
    "INT": "int",
    "SMALLINT": "smallint",
    "DOUBLE": "double",
    "FLOAT": "double",
    "REAL": "double",
    "VARCHAR": "string",
    "TEXT": "string",
    "DATE": "date",
    "TIMESTAMP": "timestamp",
    "BOOLEAN": "boolean",
}


def spark_type(kind):
    base = kind_of(kind)
    if base in ("DECIMAL", "NUMERIC"):
        return kind.lower().replace("numeric", "decimal") if "(" in kind else "decimal(18,3)"
    return SPARK_TYPES.get(base, "string")


def spark_value(value, kind):
    """A JSON value as the Python object PySpark expects for the column's type."""
    if value is None:
        return None
    base = kind_of(kind)
    if base == "DATE" and isinstance(value, str):
        return dt.date.fromisoformat(value[:10])
    if base == "TIMESTAMP" and isinstance(value, str):
        return dt.datetime.fromisoformat(value)
    if base in ("DECIMAL", "NUMERIC"):
        return decimal.Decimal(str(value))
    if base in FLOATS:
        return float(value)
    return value


def spark_session(tables):
    """One Sail server per process; each data set gets a session of its own (Spark Connect
    sessions keep their own temp views), its tables loaded as DataFrames and temp views."""
    global _server
    from pyspark.sql import SparkSession, Window
    from pyspark.sql import functions as F
    from pyspark.sql import types as T

    if _server is None:
        # The client's pandas and Arrow load first: once Sail's threads hold their stacks,
        # numpy can no longer map its own within the sandbox's address space.
        import pandas  # noqa: F401
        import pyarrow  # noqa: F401
        from pyspark.sql.connect.utils import check_dependencies

        check_dependencies()
        from pysail.spark import SparkConnectServer

        _server = SparkConnectServer(ip="127.0.0.1", port=0)
        _server.start(background=True)
    _, port = _server.listening_address
    # The sandbox has no /etc/localtime: times are UTC, as the other engines read them.
    spark = (
        SparkSession.builder.remote(f"sc://127.0.0.1:{port}")
        .config("spark.sql.session.timeZone", "UTC")
        .create()
    )
    names = {"spark": spark, "F": F, "Window": Window, "T": T}
    for name, table in tables.items():
        schema = ", ".join(f"`{column}` {spark_type(kind)}" for column, kind in table["columns"])
        kinds = [kind for _, kind in table["columns"]]
        rows = [
            tuple(spark_value(v, k) for v, k in zip(row, kinds, strict=False))
            for row in table["rows"]
        ]
        frame = spark.createDataFrame(rows, schema)
        frame.createOrReplaceTempView(name)
        names[name] = spark.table(name)
    return names


def spark_result(result):
    if not (hasattr(result, "collect") and hasattr(result, "columns")):
        raise TypeError(f"Return a Spark DataFrame, not {type(result).__name__}")
    columns = [str(column) for column in result.columns]
    rows = [[plain(value) for value in row] for row in result.limit(MAX_ROWS + 1).collect()]
    return columns, rows


def line_of(error):
    """The line of the learner's own code where the error happened."""
    if isinstance(error, SyntaxError) and error.filename == "solution.py":
        return error.lineno
    found = None
    for frame in traceback.extract_tb(error.__traceback__):
        if frame.filename == "solution.py":
            found = frame.lineno
    return found


def message_of(error, code):
    """The error as a learner reads it: their own frames only, then the error itself."""
    source = code.splitlines()
    frames = [
        frame
        for frame in traceback.extract_tb(error.__traceback__)
        if frame.filename == "solution.py"
    ]
    lines = [
        f'  File "solution.py", line {frame.lineno}\n    '
        + (source[frame.lineno - 1].strip() if 0 < (frame.lineno or 0) <= len(source) else "")
        for frame in frames
    ]
    lines.append("".join(traceback.format_exception_only(type(error), error)).strip())
    return "\n".join(lines)[:1500]


def arguments(function, frames):
    """The function's parameters matched to the tables by name, else in the tables' order."""
    import inspect

    parameters = [
        item.name
        for item in inspect.signature(function).parameters.values()
        if item.kind in (item.POSITIONAL_ONLY, item.POSITIONAL_OR_KEYWORD)
    ]
    unused = [name for name in frames if name not in parameters]
    found = []
    for name in parameters:
        if name in frames:
            found.append(frames[name])
        elif unused:
            found.append(frames[unused.pop(0)])
        else:
            raise TypeError(f"The function takes `{name}`, but there is no table left for it")
    return found


def run_one(engine, code, tables, entry, explain=False):
    printed = io.StringIO()
    try:
        names = pandas_tables(tables) if engine == "pandas" else spark_session(tables)
        if engine == "pandas":
            import numpy as np
            import pandas as pd

            names.update({"pd": pd, "np": np})
        frames = {name: names[name] for name in tables}
        program = compile(code, "solution.py", "exec")
        with contextlib.redirect_stdout(printed):
            exec(program, names)  # noqa: S102 - the learner's answer, inside the sandbox
            function = names.get(entry)
            if callable(function):
                answer = function(*arguments(function, frames))
            elif "result" in names:  # the older shape: a top-level `result`
                answer = names["result"]
            else:
                tables_list = ", ".join(tables)
                raise NameError(f"Define `def {entry}({tables_list}):` and return a DataFrame")
        if explain:  # Sail's physical plan for the answer (2026-12-02), as explain() prints it
            spark_result(answer.limit(0))
            shown = io.StringIO()
            with contextlib.redirect_stdout(shown):
                answer.explain()
            return {"plan": shown.getvalue()[:20000], "stdout": printed.getvalue()[:MAX_STDOUT]}
        columns, rows = (pandas_result if engine == "pandas" else spark_result)(answer)
        return {"columns": columns, "rows": rows, "stdout": printed.getvalue()[:MAX_STDOUT]}
    except Exception as error:  # noqa: BLE001 - every failure is the learner's to read
        return {
            "error": message_of(error, code),
            "line": line_of(error),
            "stdout": printed.getvalue()[:MAX_STDOUT],
        }


def main():
    job = json.loads(sys.stdin.read())
    sys.path.insert(0, job["site"])
    import warnings

    warnings.filterwarnings("ignore")
    results = [
        run_one(
            job["engine"], job["code"], tables, job.get("entry", "solve"), job.get("explain", False)
        )
        for tables in job["datasets"]
    ]
    sys.stdout.write(MARKER + json.dumps(results) + "\n")


if __name__ == "__main__":
    main()
