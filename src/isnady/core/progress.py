"""How far a long piece of work is, for a window's bar: tick(done, total) from the work, heard only where a window
watches it (watch). The terminal (`iy`) watches nothing, so what it prints does not change.

Bayram (2026-12-18): "yüklerken silerken bir progress bar çıksa harika olur" — the books added one by one, the parts
of the search index, the books deleted one by one at a reset: each a step of a bar that fills. The hook is the
thread's own: a window's worker thread watches, the downloads beside it do not tick.
"""

from __future__ import annotations

import threading

_local = threading.local()


class watch:  # noqa: N801 — used as `with progress.watch(fn):`
    """Within it, every tick of this thread calls fn(done, total)."""

    def __init__(self, fn) -> None:
        self._fn = fn
        self._before = None

    def __enter__(self) -> "watch":
        self._before = getattr(_local, "fn", None)
        _local.fn = self._fn
        return self

    def __exit__(self, *_exc) -> None:
        _local.fn = self._before


def tick(done: int, total: int) -> None:
    """The work has done `done` of `total` steps (said to a window watching this thread; nothing otherwise)."""
    fn = getattr(_local, "fn", None)
    if fn is not None and total > 0:
        fn(int(done), int(total))
