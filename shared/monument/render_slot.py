"""Prevent concurrent offline jobs from filling the display adapter's command queue."""

import os
from contextlib import contextmanager, nullcontext
from functools import lru_cache

# Limit work in flight, not the sample count. Work is interleaved even if two
# negatives have a long frame time. Never modify desktop or system GPU settings.
BURST = max(0, int(os.environ.get("MONUMENT_BURST", "4" if os.name == "nt" else "0")))


@lru_cache(None)
def scheduler():
    if os.name != "nt" or not BURST:
        return nullcontext
    import ctypes as ct
    import atexit
    from ctypes.wintypes import HANDLE, DWORD, BOOL, LPCWSTR

    api = ct.WinDLL("kernel32", use_last_error=True)

    def win(name, ret, *args):
        f = getattr(api, name)
        f.restype = ret
        f.argtypes = args
        return f

    create = win("CreateMutexW", HANDLE, ct.c_void_p, BOOL, LPCWSTR)
    acquire = win("WaitForSingleObject", DWORD, HANDLE, DWORD)
    release = win("ReleaseMutex", BOOL, HANDLE)
    close = win("CloseHandle", BOOL, HANDLE)
    handle = create(None, False, os.environ.get("MONUMENT_SLOT", r"Local\Monument.DisplayAdapter"))
    if not handle:
        return nullcontext
    atexit.register(close, handle)

    @contextmanager
    def slot():
        # WAIT_ABANDONED means this thread now owns the recovered mutex.
        locked = acquire(handle, 15000) in (0, 0x80)
        try:
            yield
        finally:
            if locked:
                release(handle)

    return slot
