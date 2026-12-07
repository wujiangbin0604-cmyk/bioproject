import pytest
from backend import benchmark_resources as resources


def test_resource_queue_waits_before_start_and_uses_one_reservation(tmp_path,monkeypatch):
    jobs=resources.BenchmarkJobs(tmp_path)
    readings=iter([0,8*1024**3])
    monkeypatch.setattr(resources,'available_memory_bytes',lambda:next(readings))
    monkeypatch.setattr(resources,'trim_own_working_set',lambda:True)
    monkeypatch.setattr(resources.time,'sleep',lambda _:None)
    calls=[]
    monkeypatch.setattr(resources.Jobs,'start',lambda self,*a,**k:calls.append(a) or {'started':True})
    assert jobs.start({'kind':'experiment'})=={'started':True}
    assert len(calls)==1 and jobs.cache_trims==1


def test_resource_queue_honors_agent_cancellation_before_compute(tmp_path):
    jobs=resources.BenchmarkJobs(tmp_path)
    def cancelled():
        raise RuntimeError('cancelled')
    jobs.check_wait=cancelled
    with pytest.raises(RuntimeError,match='cancelled'):
        jobs.start({'kind':'experiment'})
