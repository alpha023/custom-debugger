"""Self-test / demo:  python -m custom_debugger [--log-file PATH]"""
import argparse
import logging

from custom_debugger import COMMON_NOISY, __version__, setup_debugger

ap = argparse.ArgumentParser()
ap.add_argument("--log-file", default=None)
a = ap.parse_args()

setup_debugger(log_file=a.log_file, mute=COMMON_NOISY)
debugger = logging.getLogger("custom_debugger.demo")


def traced_function(x):
    debugger.info("Inside traced_function with x=%s", x)
    debugger.debug("debug-level trace (visible: root is at DEBUG)")
    if x < 0:
        debugger.warning("negative x=%s", x)
    return x * 2


debugger.info("custom_debugger %s is working", __version__)
traced_function(3)
traced_function(-1)
try:
    1 / 0
except ZeroDivisionError:
    debugger.exception("exceptions are logged with their traceback")
if a.log_file:
    debugger.info("also written to %s", a.log_file)
