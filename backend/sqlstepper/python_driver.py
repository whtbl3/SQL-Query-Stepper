"""Function-shaped Python interview problems (2026-11-27), as LeetCode and HackerRank ask them.

A problem's program in scripts/python_interviews_source.py is a function, then a few lines that
read stdin, call it and print. The learner writes only the function; those lines become the
hidden driver. What runs in the sandbox is the driver with the learner's code inside it:

- the learner's code runs as `solution.py` in a namespace of its own, its top-level prints
  kept apart, so a debugging print or a test of their own never spoils the output;
- the driver's call of the function is wrapped: the arguments (as given), the value returned
  (or, for a function that changes its first argument in place and returns nothing, that
  argument afterwards) and what the function printed are reported on stderr after a marker;
- the driver prints as before, so the expected stdout of every case stays the reference's.
"""

import ast
import json

MARKER = "\x00chalkline-call\x00"
SHOWN = 2000  # characters of an argument or a result kept for display


class NotAFunction(ValueError):
    """A program without the one function its driver calls."""


def split(source: str) -> tuple[str, str, str]:
    """(the function part, the driver part, the called function's name)."""
    tree = ast.parse(source)
    defs = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))]
    rest = [node for node in tree.body if not isinstance(node, (ast.FunctionDef, ast.ClassDef))]
    called = {
        node.func.id
        for node in ast.walk(ast.Module(body=rest, type_ignores=[]))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    }
    names = [node.name for node in defs if node.name in called]
    if len(names) != 1:
        raise NotAFunction(f"expected one function called by the driver, found {names}")
    lines = source.splitlines()
    # A constant the function reads (VALUES = {...}) goes with it, unless it reads input.
    used = {
        node.id
        for fn in defs
        for node in ast.walk(fn)
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)
    }

    def constant(node):
        targets = node.targets if isinstance(node, ast.Assign) else [getattr(node, "target", None)]
        names = {t.id for t in targets if isinstance(t, ast.Name)}
        reads_input = any(
            isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "input"
            for n in ast.walk(node)
        )
        literal = getattr(node, "value", None) is not None and not any(
            isinstance(n, ast.Call) for n in ast.walk(node.value)
        )
        return (
            isinstance(node, (ast.Assign, ast.AnnAssign))
            and names & used
            and literal
            and not reads_input
        )

    constants = [node for node in rest if constant(node)]
    rest = [node for node in rest if node not in constants]
    imports = [node for node in rest if isinstance(node, (ast.Import, ast.ImportFrom))]
    # The imports go with the function too: it may need them (defaultdict…).
    head = "".join(ast.unparse(node) + "\n" for node in imports + constants)
    function = (head + "\n\n" if head else "") + "\n".join(
        "\n".join(lines[node.lineno - 1 - len(node.decorator_list) : node.end_lineno])
        for node in defs
    )
    body = [node for node in rest if node not in imports]
    driver = "\n".join(ast.unparse(node) for node in imports + body)
    return function + "\n", driver + "\n", names[0]


class _Rename(ast.NodeTransformer):
    def __init__(self, name):
        self.name = name

    def visit_Call(self, node):
        self.generic_visit(node)
        if isinstance(node.func, ast.Name) and node.func.id == self.name:
            node.func = ast.Name(id="_chalk_call", ctx=ast.Load())
        return node


def wrap(driver: str, name: str) -> str:
    """The driver with its call of `name` going through the recorder."""
    tree = _Rename(name).visit(ast.parse(driver))
    return ast.unparse(ast.fix_missing_locations(tree))


TEMPLATE = """\
import contextlib as _chalk_cl, copy as _chalk_copy, io as _chalk_io, json as _chalk_json
import sys as _chalk_sys

def _chalk_type(value):
    if value is None:
        return "None"
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, (int, float, str)):
        return type(value).__name__
    if isinstance(value, (list, tuple, set)):
        inner = sorted({{_chalk_type(item) for item in value}})
        kind = type(value).__name__
        if not inner:
            return kind
        if len(inner) == 1:
            return f"{{kind}}[{{inner[0]}}]"
        # Mixed scalars read as a union; mixed with lists (nested input), as plain list.
        if any("[" in item or item in ("list", "tuple", "set") for item in inner):
            return kind
        return f"{{kind}}[{{' | '.join(inner)}}]"
    if isinstance(value, dict):
        return "dict"
    return type(value).__name__

def _chalk_shown(value):
    text = repr(value)
    return text if len(text) <= {shown} else text[:{shown}] + " …"

_chalk_space = {{"__name__": "solution"}}
_chalk_top = _chalk_io.StringIO()
with _chalk_cl.redirect_stdout(_chalk_top):
    exec(compile({source!r}, "solution.py", "exec"), _chalk_space)
if not callable(_chalk_space.get({name!r})):
    _chalk_sys.stderr.write("NameError: define the function `{name}` (keep its name)\\n")
    raise SystemExit(1)
_chalk_calls = []

def _chalk_call(*args):
    given = _chalk_copy.deepcopy(args)
    first = not _chalk_calls
    if first:
        # The input is kept before the call, so a function that fails still shows it.
        _chalk_calls.append({{
            "args": [_chalk_shown(item) for item in given],
            "arg_types": [_chalk_type(item) for item in given],
            "result": None,
            "result_type": "None",
            "stdout": _chalk_top.getvalue()[:4000],
        }})
    printed = _chalk_io.StringIO()
    try:
        with _chalk_cl.redirect_stdout(printed):
            result = _chalk_space[{name!r}](*args)
            # A generator (yield) is read once here; the driver gets the values as a list.
            if hasattr(result, "__next__"):
                result = list(result)
    finally:
        if first:
            _chalk_calls[0]["stdout"] = (_chalk_top.getvalue() + printed.getvalue())[:4000]
    if first:
        shown = args[0] if result is None and args and isinstance(args[0], list) else result
        _chalk_calls[0].update(result=_chalk_shown(shown), result_type=_chalk_type(result))
    return result

try:
{driver}
finally:
    _chalk_sys.stdout.flush()
    _chalk_sys.stderr.write("\\n{marker}" + _chalk_json.dumps(_chalk_calls[:1]) + "\\n")
"""


def program(source: str, driver: str, name: str) -> str:
    """What the sandbox runs: the learner's `source` inside the problem's driver."""
    body = "\n".join("    " + line if line else "" for line in wrap(driver, name).splitlines())
    return TEMPLATE.format(
        source=source,
        name=name,
        driver=body or "    pass",
        # Written escaped: a program's text cannot hold a NUL; the escape prints one.
        marker=MARKER.encode("unicode_escape").decode(),
        shown=SHOWN,
    )


def report(stderr: str) -> tuple[dict | None, str]:
    """(the recorded call, if any; stderr without the report)."""
    if MARKER not in stderr:
        return None, stderr
    before, _, after = stderr.rpartition(MARKER)
    line, _, rest = after.partition("\n")
    try:
        calls = json.loads(line)
    except ValueError:
        calls = []
    # A traceback, if the function failed, comes after the report.
    return (calls[0] if calls else None), (before.rstrip("\n") + "\n" + rest).strip("\n")


def merged(kinds: list[str]) -> str:
    """One type for what every case gave: the same, or the broader container."""
    found = [kind for kind in dict.fromkeys(kinds) if kind not in ("list", "None")] or list(
        dict.fromkeys(kinds)
    )
    if len(found) == 1:
        return found[0]
    bases = {kind.split("[")[0] for kind in found}
    return bases.pop() if len(bases) == 1 else " | ".join(found)


def signature(name: str, params: list[str], arg_types: list[str], result_type: str) -> str:
    """`def two_sum(nums: list[int], target: int) -> list[int]:`"""
    typed = ", ".join(
        f"{param}: {kind}" if kind not in ("None", "NoneType") else param
        for param, kind in zip(params, arg_types, strict=False)
    )
    returns = "None" if result_type in ("None", "NoneType") else result_type
    return f"def {name}({typed}) -> {returns}:"


def parameters(function: str, name: str) -> list[str]:
    tree = ast.parse(function)
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
    return [arg.arg for arg in node.args.args]


def annotate(function: str, name: str, header: str) -> str:
    """The function part with its `def` line replaced by the typed header."""
    tree = ast.parse(function)
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
    lines = function.splitlines()
    start = node.lineno - 1
    # A header written over several lines ends where the body begins.
    end = start + 1 if lines[start].rstrip().endswith(":") else node.body[0].lineno - 1
    return "\n".join(lines[:start] + [header] + lines[end:]) + "\n"
