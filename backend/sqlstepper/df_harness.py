"""Runs a learner's pandas or PySpark answer inside the Python sandbox (2026-11-26).

This file is the sandbox's main.py, not imported by the server. It reads one JSON job from
stdin: {"engine", "site", "code", "datasets": [{tables}, ...]}, runs the code once per data
set in a fresh namespace where every table is a DataFrame under its own name, and prints,
after a marker line, one JSON list: per data set {"columns", "rows", "stdout"} or
{"error", "line"}. The learner's prints go to a buffer, so they cannot fake the output.
PySpark is sqlframe's PySpark API over an in-memory DuckDB.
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


_spark = None


def spark_session(tables):
    """sqlframe keeps one session per process, so there is one DuckDB connection: before
    each data set every table and view in it (the learner's temp views too) is dropped and
    the data set's tables are loaded afresh."""
    global _spark
    import duckdb

    if _spark is None:
        from sqlframe import activate
        from sqlframe.duckdb import DuckDBSession

        connection = duckdb.connect(config={"threads": "1", "enable_external_access": "false"})
        activate("duckdb", conn=connection)
        _spark = (DuckDBSession(conn=connection), connection)
    spark, connection = _spark
    for kind, name in connection.execute(
        "SELECT 'VIEW', view_name FROM duckdb_views() WHERE NOT internal"
        " UNION ALL SELECT 'TABLE', table_name FROM duckdb_tables() WHERE NOT internal"
    ).fetchall():
        connection.execute(f'DROP {kind} IF EXISTS "{name}"')
    for name, table in tables.items():
        columns = ", ".join(f'"{column}" {kind}' for column, kind in table["columns"])
        connection.execute(f'CREATE TABLE "{name}" ({columns})')
        if table["rows"]:
            slots = ", ".join("?" for _ in table["columns"])
            connection.executemany(f'INSERT INTO "{name}" VALUES ({slots})', table["rows"])
    from pyspark.sql import Window
    from pyspark.sql import functions as F
    from pyspark.sql import types as T

    names = {"spark": spark, "F": F, "Window": Window, "T": T}
    names.update({name: spark.table(name) for name in tables})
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


def run_one(engine, code, tables, entry):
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
        run_one(job["engine"], job["code"], tables, job.get("entry", "solve"))
        for tables in job["datasets"]
    ]
    sys.stdout.write(MARKER + json.dumps(results) + "\n")


if __name__ == "__main__":
    main()
