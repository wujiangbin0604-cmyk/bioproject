import threading
import time
from pathlib import Path
from backend.app.services.lab_jobs import LabJobs, TaskConflict
from .memory import ResearchMemory
from .evidence import EvidenceManager
from .report import ReportGenerator
from .evaluator import ResultEvaluator
from .tools import ToolExecutor
from .planner import AdaptivePlanner, understand
from .provider import configured_provider
from .search_policy import SearchPolicy

class BudgetExceeded(Exception):
    pass

class Stopped(Exception):
    pass

TERMINAL={'completed','failed','cancelled','budget_exhausted','paused'}

class AgentOrchestrator:
    def __init__(self,project,datasets,jobs,provider_factory=None):
        self.project=Path(project)
        self.datasets,self.jobs=datasets,jobs
        self.provider_factory=provider_factory or configured_provider
        self.memory=ResearchMemory(self.project/'research_memory')
        self.evidence=EvidenceManager(self.project,self.memory)
        self.reports=ReportGenerator(self.project,self.memory,self.evidence)
        self.evaluator=ResultEvaluator()
        self.executor=ToolExecutor(self)
        self.planner=AdaptivePlanner()
        self.search_policy=SearchPolicy()
        self.lock=threading.RLock()
        self.threads={}; self.clocks={}
        self.leases=LabJobs(self.memory.root)
        # An interrupted API never silently restarts costly research.
        try:
            recovery_guard=self.leases._acquire()
        except TaskConflict:
            recovery_guard=None
        if recovery_guard:
            try:
                for s in self.memory.list():
                    if s['status'] not in TERMINAL:
                        self.memory.patch(s['task_id'],status='paused',error='服务曾中断；检查已保存实验后可恢复任务')
            finally:
                recovery_guard.close()

    def create(self,request):
        request=understand(request)
        provider=None if request.mode=='fixed' else self.provider_factory(self.project)
        with self.lock:
            guard=self.leases._acquire()
            try:
                state=self.memory.create(request)
                self.memory.patch(state['task_id'],provider=provider.name if provider else 'adaptive-policy (无LLM)')
                self._launch(state['task_id'],guard,provider)
                return self.memory.get(state['task_id'])
            except Exception:
                guard.close(); raise

    def _launch(self,key,guard,provider):
        thread=threading.Thread(target=self.run,args=(key,guard,provider),daemon=True)
        self.threads[key]=thread
        thread.start()

    def resume(self,key):
        with self.lock:
            state=self.memory.get(key)
            if state['status']!='paused' or key in self.threads:
                raise TaskConflict('只有已暂停且计算停止的任务可以恢复')
            provider=None if state['request']['mode']=='fixed' else self.provider_factory(self.project)
            guard=self.leases._acquire()
            self.memory.patch(key,status='queued',error=None)
            self._launch(key,guard,provider)
            return self.memory.get(key)

    def control(self,key,action):
        with self.lock:
            s=self.memory.get(key)
            if action=='resume':
                return self.resume(key)
            if s['status']=='paused' and action=='cancel':
                return self.memory.patch(key,status='cancelled')
            if s['status'] in TERMINAL:
                raise TaskConflict('任务当前状态不支持此操作')
            return self.memory.patch(key,status='pause_requested' if action=='pause' else 'cancel_requested')

    def check(self,key):
        s=self.memory.get(key)
        if s['status'] in {'pause_requested','cancel_requested'}:
            raise Stopped(s['status'])
        if key in self.clocks:
            start,base=self.clocks[key]
            elapsed=base+time.monotonic()-start
            self.memory.patch(key,'clock',elapsed_seconds=elapsed)
            if elapsed>=s['request']['constraints']['max_seconds']:
                raise BudgetExceeded('运行时间预算已用尽')

    def reserve_fits(self,key,number):
        def change(s):
            if s['used_fits']+number>s['request']['constraints']['max_fits']:
                raise BudgetExceeded('模型拟合预算已用尽')
            s['used_fits']+=number
        self.memory.update(key,'compute_reserved',change)

    def run(self,key,guard,provider):
        state=self.memory.get(key)
        self.clocks[key]=(time.monotonic(),state['elapsed_seconds'])
        status='completed'; error=None
        rejected=0
        self.memory.update(key,'started',lambda s:s.update(status='running' if s['status']=='queued' else s['status'],assistant_stream=''))
        try:
            # Reconcile completed child jobs from interrupted calls before planning another experiment.
            for call in state['calls']:
                if call['status']=='running' or call['status']=='failed' and call.get('experiment_id'):
                    exp=call.get('experiment_id')
                    if exp:
                        child=self.jobs.get(exp)
                        if child['status']=='completed' and call['name']=='create_experiment':
                            self.executor._remember(key,self.executor.summary(exp))
                            self.executor.bind(key,self.evidence.artifacts(exp))
                    if call['status']=='running':
                        def close(s, cid=call['call_id']):
                            next(c for c in s['calls'] if c['call_id']==cid).update(status='failed',error='服务中断，原调用未完整返回；已核对实验状态')
                        self.memory.update(key,'recovered_call',close)
            while True:
                self.check(key)
                state=self.memory.get(key)
                evaluation=self.evaluator.evaluate(state)
                self.memory.patch(key,evaluation=evaluation)
                state=self.memory.get(key)
                if provider:
                    guidance=self.search_policy.advise(state)
                    self.memory.patch(key,search_guidance=guidance)
                    state=self.memory.get(key)
                    self.memory.patch(key,assistant_stream='')
                    def delta(text):
                        self.check(key)
                        self.memory.update(key,'message_delta',lambda s:s.update(assistant_stream=s.get('assistant_stream','')+text))
                    choice=provider.decide(state,self.executor.registry.descriptions(),self.memory.history(state['session_id']),
                                           delta,state['request']['constraints']['max_seconds']-state['elapsed_seconds'])
                    if not self.search_policy.validate(guidance,choice):
                        rejected+=1
                        feedback=f"当前阶段为{guidance['phase']}：{guidance['reason']}；请从建议实验及允许工具继续"
                        self.memory.patch(key,planning_feedback=feedback)
                        def reject(s):
                            s['decisions'].append(feedback)
                            s.setdefault('planning_rejections',[]).append(dict(choice=choice,feedback=feedback))
                        self.memory.update(key,'planning_rejected',reject)
                        if rejected>=3:
                            raise ValueError('模型连续三次偏离当前可执行计划')
                        continue
                    rejected=0
                    self.memory.patch(key,planning_feedback=None)
                    if not choice['name']:
                        if len(state['experiments'])<state['request']['constraints'].get('min_candidates',1) or not state['report']:
                            raise ValueError('模型未完成实验与报告便结束任务')
                        break
                else:
                    choice=self.planner.next(state,self.datasets.list())
                    if not choice:
                        break
                def plan(s):
                    s['plans'].append({'revision':len(s['plans'])+1,**choice})
                    s['decisions'].append(choice['reason'])
                    s['progress']=min(95,10+80*len(s['experiments'])/s['request']['constraints']['max_experiments'])
                self.memory.update(key,'plan_updated',plan)
                self.memory.message(state['session_id'],'assistant',choice['reason'],key)
                try:
                    self.executor.invoke(key,choice['name'],choice['arguments'])
                except (ValueError,TaskConflict) as exc:
                    # Invalid model parameters and failed experiments are observations, never invented results.
                    self.memory.update(key,'decision',lambda s:s['decisions'].append(f"工具失败：{choice['name']}：{exc}"))
                    if not provider and choice['name']!='create_experiment':
                        raise
        except Stopped as exc:
            status='paused' if str(exc)=='pause_requested' else 'cancelled'
        except BudgetExceeded as exc:
            status='budget_exhausted'; error=str(exc)
        except Exception as exc:
            status='failed'; error=f'{type(exc).__name__}: {exc}'
        finally:
            try:
                # Cancel only this agent's currently running child; preserve existing manual experiments.
                current=self.memory.get(key)
                for call in current['calls']:
                    exp=call.get('experiment_id')
                    if exp and exp in self.jobs.processes:
                        self.jobs.cancel(exp)
                start,base=self.clocks[key]
                self.memory.patch(key,elapsed_seconds=base+time.monotonic()-start,error=error)
                final=self.memory.get(key)
                if status=='completed' and final['status'] in {'pause_requested','cancel_requested'}:
                    status='paused' if final['status']=='pause_requested' else 'cancelled'
                self.memory.patch(key,evaluation=self.evaluator.evaluate(final))
                if status not in {'paused','cancelled'}:
                    if len(final['experiments'])<final['request']['constraints'].get('min_candidates',1) and status=='completed':
                        status='failed'; error='实际完成候选数低于任务要求'
                        self.memory.patch(key,error=error)
                    # Finalization is mandatory even when compute/tool budgets have expired.
                    path=self.reports.generate(key)
                    ref=self.evidence.reference(path)
                    self.executor.bind(key,[ref]); self.memory.patch(key,report=ref['path'])
                    archive=self.reports.export(key)
                    self.executor.bind(key,[self.evidence.reference(archive)])
                self.memory.patch(key,status=status,error=error,progress=100 if status=='completed' else final['progress'],current_experiment=None)
            except Exception as exc:
                self.memory.patch(key,status='failed',error=f'任务收尾失败：{type(exc).__name__}: {exc}',current_experiment=None)
            finally:
                with self.lock:
                    self.clocks.pop(key,None); self.threads.pop(key,None); guard.close()

    def shutdown(self):
        for key in list(self.threads):
            try:
                self.control(key,'pause')
            except (TaskConflict,FileNotFoundError):
                pass
        for thread in list(self.threads.values()):
            thread.join(timeout=65)
