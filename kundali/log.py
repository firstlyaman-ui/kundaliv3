"""One way to note a part of a report that could not be worked out.

Some parts of a report are optional (an extra yoga list, a KP table, a transit note). When one of them fails, the
report still goes out without that part, and the reason is written to the server log, once per place in the code,
so a real fault shows up in Vercel's logs instead of vanishing. Nothing here is ever shown to the customer."""
import logging, sys

_log = logging.getLogger("kv3.calc")
_seen = set()


def skipped(what: str = "") -> None:
    """Call inside an `except` block. Logs the error with its traceback the first time each place fails."""
    f = sys._getframe(1)
    key = (f.f_code.co_filename, f.f_lineno)
    if key in _seen:
        return
    _seen.add(key)
    where = f"{f.f_code.co_filename.rsplit('kundali', 1)[-1]}:{f.f_lineno} {f.f_code.co_name}"
    _log.warning("left out of the report: %s (%s)", what or "an optional part", where, exc_info=True)
