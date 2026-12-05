import hashlib
import json
from pathlib import Path
from backend.app.platform2.data import digest
from backend.app.platform2.engine import runtime

class EvidenceManager:
    def __init__(self, project, memory):
        self.project, self.memory = Path(project), memory

    def reference(self, path, experiment_id=None):
        resolved=Path(path).resolve()
        if not resolved.is_relative_to(self.project.resolve()) or not resolved.is_file():
            raise ValueError('工件不在当前项目内')
        return {'path':resolved.relative_to(self.project.resolve()).as_posix(), 'sha256':digest(resolved),
                'bytes':resolved.stat().st_size, 'experiment_id':experiment_id}

    def fingerprint(self, config, meta):
        sources={f'{root.name}/{p.name}':digest(p) for root in [Path(__file__).parent,Path(__file__).parent.parent/'platform2'] for p in root.glob('*.py')}
        value={'configuration':config,'version':meta['version'],'matrix':meta['matrix_sha256'],
               'samples':meta['samples_sha256'],'runtime':runtime(),'engine_sources':sources,'validation':'development_only_v1'}
        return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()

    def artifacts(self, experiment_id):
        folder=self.project/'experiment_runs'/experiment_id
        return [self.reference(p,experiment_id) for p in folder.glob('*.json') if p.name not in {'state.json','resource_usage.json'}]

    def resolve(self, task_id, relative):
        state=self.memory.get(task_id)
        refs=[e for e in state['evidence'] if e['path']==relative]
        if not refs:
            raise FileNotFoundError('工件未绑定到此任务')
        path=(self.project/relative).resolve()
        if not path.is_relative_to(self.project.resolve()) or not path.is_file() or digest(path)!=refs[-1]['sha256']:
            raise ValueError('工件缺失或摘要已变化')
        return path
