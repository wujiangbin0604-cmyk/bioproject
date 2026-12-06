"""Uniform resource queue for all benchmark arms; only the caller's cache is trimmed."""
import gc
import os
import time
from backend.app.lab_config import limits
from backend.app.platform2.jobs import Jobs
from backend.app.services.lab_jobs import TaskConflict
from backend.app.services.lab_resources import available_memory_bytes


def trim_own_working_set():
    gc.collect()
    if os.name!='nt':
        return False
    import ctypes
    from ctypes import wintypes
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.GetCurrentProcess.restype=wintypes.HANDLE
    empty=kernel.K32EmptyWorkingSet
    empty.argtypes=[wintypes.HANDLE]; empty.restype=wintypes.BOOL
    return bool(empty(kernel.GetCurrentProcess()))


class BenchmarkJobs(Jobs):
    def __init__(self,project):
        super().__init__(project)
        self.check_wait=lambda:None
        self.resource_wait_seconds=0.
        self.cache_trims=0

    def start(self,*args,**kwargs):
        started=time.monotonic(); trimmed=False
        threshold=(limits()['minimum_available_memory_mb']+64)*1024**2
        try:
            while True:
                self.check_wait()
                if available_memory_bytes()<threshold:
                    if not trimmed:
                        self.cache_trims+=int(trim_own_working_set()); trimmed=True
                    if time.monotonic()-started>90:
                        raise TaskConflict('评测资源等待超时，保留任务记录并停止本轮')
                    time.sleep(.5)
                    continue
                try:
                    return super().start(*args,**kwargs)
                except TaskConflict as exc:
                    if '可用内存不足' not in str(exc):
                        raise
                    trimmed=False
        finally:
            self.resource_wait_seconds+=time.monotonic()-started
