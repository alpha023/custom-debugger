"""Amit's custom debugger -- project-independent copy of elogitnorm's
``openood/utils/debugger.py`` (``setup_debugger``).

Called with no arguments it behaves exactly like the original:
root logger at DEBUG, coloredlogs on stdout, and every record shows
``time | LEVEL | logger | file:lineno | func() | message``;
it returns immediately if the root logger already has handlers.

Optional extras (all off by default):
  log_file  also write every record (plain text, full date) to a file
  force     replace existing root handlers instead of returning early
  mute      third-party loggers to pin at WARNING (e.g. "PIL", "matplotlib")

Usage in any file:
    import logging
    debugger = logging.getLogger(__name__)
    debugger.info("x=%s shape=%s", x, x.shape)

and once, in the entry point (after argparse, never at import time):
    from custom_debugger import setup_debugger
    setup_debugger()
"""
import logging
import os
import sys

__all__ = ["setup_debugger", "get_debugger", "DEFAULT_LEVEL", "FMT", "DATEFMT", "FILE_FMT", "COMMON_NOISY"]
__version__ = "1.0.0"

DEFAULT_LEVEL = logging.DEBUG

FMT = (
    "%(asctime)s | "
    "%(levelname)-8s | "
    "%(name)s | "
    "%(filename)s:%(lineno)d | "
    "%(funcName)s() | "
    "%(message)s"
)
DATEFMT = "%H:%M:%S"
FILE_FMT = FMT
FILE_DATEFMT = "%Y-%m-%d %H:%M:%S"

# Libraries that flood the output when the root logger is at DEBUG.
COMMON_NOISY = ("PIL", "matplotlib", "urllib3", "h5py", "numba", "fsspec", "asyncio", "filelock")


def setup_debugger(level=DEFAULT_LEVEL, log_file=None, force=False, mute=(), stream=None):
    """Install the debugger on the root logger. Returns the root logger."""
    root_logger = logging.getLogger()

    if root_logger.handlers:
        if not force:
            return root_logger  # original behaviour: first setup wins
        for h in list(root_logger.handlers):
            root_logger.removeHandler(h)

    root_logger.setLevel(level)
    stream = stream or sys.stdout

    try:
        import coloredlogs

        coloredlogs.install(level=level, logger=root_logger, stream=stream, fmt=FMT, datefmt=DATEFMT)
    except ImportError:  # same format, just without colours
        h = logging.StreamHandler(stream)
        h.setLevel(level)
        h.setFormatter(logging.Formatter(FMT, datefmt=DATEFMT))
        root_logger.addHandler(h)

    if log_file:
        os.makedirs(os.path.dirname(os.path.abspath(log_file)), exist_ok=True)
        fh = logging.FileHandler(log_file, mode="a")
        fh.setLevel(level)
        fh.setFormatter(logging.Formatter(FILE_FMT, datefmt=FILE_DATEFMT))
        root_logger.addHandler(fh)

    for name in mute:
        logging.getLogger(name).setLevel(logging.WARNING)

    return root_logger


def get_debugger(name=None):
    """Shorthand for ``logging.getLogger(name)``."""
    return logging.getLogger(name)
