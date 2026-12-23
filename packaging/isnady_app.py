"""Entry point of the desktop applications (exe, AppImage, macOS app): the isnady window.

`isnady --isnady-job …`: the application started again by itself for a long computation, in a process of its own
beside the window (core.stats_jobs, PERF4); it opens no window and ends when the computation is done."""

import sys

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--isnady-job":
        from isnady.core import stats_jobs

        sys.exit(stats_jobs._main(sys.argv[2:]))
    from isnady.main import gui_main

    sys.exit(gui_main())
