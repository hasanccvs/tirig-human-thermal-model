"""Desktop interface.

Anaconda ships an old ``icuuc.dll`` that Qt picks up instead of the one in
Windows, and Qt then fails to load. Loading the system copy first avoids it.
"""
import ctypes
import os
import sys

if sys.platform == "win32":
    _icu = os.path.join(os.environ["SystemRoot"], "System32", "icuuc.dll")
    if os.path.exists(_icu):
        ctypes.WinDLL(_icu)
