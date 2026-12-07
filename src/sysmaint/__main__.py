"""Entry point for `python -m sysmaint` and standalone PyInstaller builds."""

import multiprocessing

from sysmaint.cli import main

if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
