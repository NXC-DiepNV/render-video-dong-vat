"""Keep the Windows venv launcher and all of its descendants in one kernel job."""

import ctypes as ct
import subprocess
from ctypes import wintypes as w

kernel = ct.WinDLL("kernel32", use_last_error=True)
kernel.CreateJobObjectW.restype = w.HANDLE
kernel.CreateJobObjectW.argtypes = (w.LPVOID, w.LPCWSTR)
kernel.AssignProcessToJobObject.argtypes = (w.HANDLE, w.HANDLE)
kernel.TerminateJobObject.argtypes = (w.HANDLE, w.UINT)
kernel.CloseHandle.argtypes = (w.HANDLE,)
kernel.SetInformationJobObject.argtypes = (w.HANDLE, ct.c_int, w.LPVOID, w.DWORD)


class Limits(ct.Structure):
    _fields_ = [
        ("process_time", ct.c_longlong),
        ("job_time", ct.c_longlong),
        ("flags", w.DWORD),
        ("min_ws", ct.c_size_t),
        ("max_ws", ct.c_size_t),
        ("active", w.DWORD),
        ("affinity", ct.c_size_t),
        ("priority", w.DWORD),
        ("schedule", w.DWORD),
        ("io", ct.c_ulonglong * 6),
        ("memory", ct.c_size_t * 4),
    ]


class WinJob:
    def __init__(self, child: subprocess.Popen) -> None:
        self.handle = kernel.CreateJobObjectW(None, None)
        limits = Limits(flags=0x2000)  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        if (
            not self.handle
            or not kernel.SetInformationJobObject(self.handle, 9, ct.byref(limits), ct.sizeof(limits))
            or not kernel.AssignProcessToJobObject(self.handle, int(child._handle))
        ):
            error = ct.WinError(ct.get_last_error())
            self.close()
            child.kill()
            raise error

    def close(self) -> None:
        if self.handle:
            kernel.CloseHandle(self.handle)
            self.handle = None
