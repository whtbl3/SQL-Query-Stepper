# Loaded once into Pyodide (spec 061) before any learner program runs in the browser.
# It runs a program the way `python main.py < input` would: input() and sys.stdin read the
# given text, print goes to a captured stdout, an uncaught exception prints its traceback
# (the program's frames only) to stderr, and SystemExit gives the exit code.
import asyncio
import io
import linecache
import sys
import time
import traceback

OUTPUT_LIMIT = 64 * 1024


class OutputLimit(Exception):
    pass


class _Capped(io.StringIO):
    def write(self, text):
        if self.tell() + len(text) > OUTPUT_LIMIT:
            super().write(text[: max(0, OUTPUT_LIMIT - self.tell())])
            raise OutputLimit("output limit")
        return super().write(text)


# asyncio.run needs WebAssembly stack switching in Pyodide, which most browsers lack. This
# loop runs a coroutine to the end synchronously instead: nothing waits on I/O in a lesson,
# only on timers, which it waits out.
class _Timers:
    def select(self, timeout):
        if timeout:
            end = time.monotonic() + timeout
            while time.monotonic() < end:
                pass
        return []

    def close(self):
        pass


class _Loop(asyncio.BaseEventLoop):
    def __init__(self):
        super().__init__()
        self._selector = _Timers()

    def _process_events(self, event_list):
        pass

    def _write_to_self(self):
        pass


def _asyncio_run(main, *, debug=None, loop_factory=None):
    outer = asyncio.events._get_running_loop()
    asyncio.events._set_running_loop(None)
    loop = _Loop()
    try:
        return loop.run_until_complete(main)
    finally:
        try:
            pending = asyncio.all_tasks(loop)
            for task in pending:
                task.cancel()
            if pending:
                loop.run_until_complete(asyncio.gather(*pending, return_exceptions=True))
        finally:
            loop.close()
            asyncio.events._set_running_loop(outer)


asyncio.run = _asyncio_run


def chalkline_run(source, given):
    """Runs `source` as main.py with `given` as its input; returns (stdout, stderr, code,
    status), status being ok, error or output_limit."""
    out, err = _Capped(), _Capped()
    saved = sys.stdin, sys.stdout, sys.stderr
    sys.stdin, sys.stdout, sys.stderr = io.StringIO(given), out, err
    code, status = 0, "ok"
    # The traceback quotes the program's lines, as CPython does for a file.
    linecache.cache["main.py"] = (len(source), None, source.splitlines(True), "main.py")
    try:
        try:
            exec(compile(source, "main.py", "exec"), {"__name__": "__main__"})
        except SystemExit as stop:
            if stop.code is None:
                code = 0
            elif isinstance(stop.code, int):
                code = stop.code
            else:
                print(stop.code, file=err)
                code = 1
        except OutputLimit:
            code, status = 1, "output_limit"
        except BaseException as error:  # noqa: BLE001 - the learner's error, reported
            frames = error.__traceback__.tb_next if error.__traceback__ else None
            try:
                traceback.print_exception(type(error), error, frames, file=err)
            except OutputLimit:
                pass
            code = 1
        try:
            sys.stdout.flush()
        except OutputLimit:
            status = "output_limit"
    finally:
        sys.stdin, sys.stdout, sys.stderr = saved
    if status == "ok" and code != 0:
        status = "error"
    return out.getvalue(), err.getvalue(), code, status


# An interactive Run (2026-11-13): the page has no way to pause a program mid-input(), so it
# runs the program again from the start each time the learner types a line, giving it every
# line typed so far. When the program wants a line it has not been given, NeedInput stops
# it; the page shows what it printed and waits at a prompt. Each line read is echoed into
# the output between \x02 and \x03, so the page can show the transcript as a terminal does.
class NeedInput(BaseException):
    pass


class _Keyboard(io.TextIOBase):
    def __init__(self, lines, closed, out):
        self._lines = list(lines)
        self._closed = closed
        self._out = out

    def readable(self):
        return True

    def _echo(self, line):
        io.StringIO.write(self._out, "\x02" + line + "\x03\n")

    def readline(self, size=-1):
        if self._lines:
            line = self._lines.pop(0)
            self._echo(line)
            return line + "\n"
        if self._closed:
            return ""
        raise NeedInput()

    def read(self, size=-1):
        lines, self._lines = self._lines, []
        for line in lines:
            self._echo(line)
        if not self._closed:
            raise NeedInput()
        return "".join(line + "\n" for line in lines)

    def readlines(self, hint=-1):
        return self.read().splitlines(True)

    def __iter__(self):
        while True:
            line = self.readline()
            if not line:
                return
            yield line


def chalkline_session(source, typed, closed):
    """Runs `source` with the lines typed so far (a JSON list); `closed` means the learner
    ended the input (Ctrl+D). Returns (stdout, stderr, code, status); status "input" means
    the program is waiting for another line."""
    import json

    out, err = _Capped(), _Capped()
    saved = sys.stdin, sys.stdout, sys.stderr
    sys.stdin, sys.stdout, sys.stderr = _Keyboard(json.loads(typed), closed, out), out, err
    code, status = 0, "ok"
    linecache.cache["main.py"] = (len(source), None, source.splitlines(True), "main.py")
    try:
        try:
            exec(compile(source, "main.py", "exec"), {"__name__": "__main__"})
        except NeedInput:
            status = "input"
        except SystemExit as stop:
            if stop.code is None:
                code = 0
            elif isinstance(stop.code, int):
                code = stop.code
            else:
                print(stop.code, file=err)
                code = 1
        except OutputLimit:
            code, status = 1, "output_limit"
        except BaseException as error:  # noqa: BLE001 - the learner's error, reported
            frames = error.__traceback__.tb_next if error.__traceback__ else None
            try:
                traceback.print_exception(type(error), error, frames, file=err)
            except OutputLimit:
                pass
            code = 1
        try:
            sys.stdout.flush()
        except OutputLimit:
            status = "output_limit"
    finally:
        sys.stdin, sys.stdout, sys.stderr = saved
    if status == "ok" and code != 0:
        status = "error"
    return out.getvalue(), err.getvalue(), code, status
