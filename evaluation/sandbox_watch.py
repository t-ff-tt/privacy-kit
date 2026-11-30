"""Run a script under an audit hook that counts only what the sandbox denies.

Usage: python3 -I -B sandbox_watch.py <counts.json> <script> [args ...]

On this machine the sandbox's denials do not reach the system log (tested on
2026-11-21 with the plain profile, with `(debug deny)` and with `(trace ...)`), so
this harness keeps a log of its own, of operations only: it runs <script> as
__main__ in this process, after an audit hook that counts the opens for writing
under the reserve folder, the network calls and the child processes started. It
writes to <counts.json> only those counts, the exit status and the exception's
class name, never its message nor a traceback. The script's stdout is untouched;
its stderr is the caller's to discard. A child process is counted, not watched:
its own operations are outside this hook.
"""
import json
import os
import runpy
import sys

RESERVE = os.path.realpath(os.path.expanduser("~/.local/share/privacy-kit/reserve"))
WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC
NETWORK = {"socket.connect", "socket.getaddrinfo", "socket.bind", "socket.sendto", "socket.gethostbyname"}
counts = {"reserve_write": 0, "network": 0, "subprocess": 0}


def hook(event, args):
    try:
        if event == "open":
            path, mode, flags = args
            if path is None or isinstance(path, int):
                return
            writing = (isinstance(mode, str) and any(c in mode for c in "wax+")) or (
                isinstance(flags, int) and flags & WRITE_FLAGS)
            if writing:
                full = os.path.realpath(os.fsdecode(path))
                if full == RESERVE or full.startswith(RESERVE + os.sep):
                    counts["reserve_write"] += 1
        elif event in NETWORK:
            counts["network"] += 1
        elif event == "subprocess.Popen":
            counts["subprocess"] += 1
    except Exception:
        pass


def main():
    out_path, target = sys.argv[1], sys.argv[2]
    sys.argv = [target] + sys.argv[3:]
    status, exception = 0, None
    sys.addaudithook(hook)
    try:
        runpy.run_path(target, run_name="__main__")
    except SystemExit as stop:
        status = stop.code if isinstance(stop.code, int) else (0 if stop.code is None else 1)
    except BaseException as error:
        status, exception = 1, type(error).__name__
    finally:
        sys.stdout.flush()
        with open(out_path, "w", encoding="utf-8") as handle:
            json.dump(dict(counts, status=status, exception=exception), handle)
    return status


if __name__ == "__main__":
    sys.exit(main())
