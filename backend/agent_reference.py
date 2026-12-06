"""Load the frozen pre-optimization Agent for matched reference measurements."""
from functools import lru_cache
import hashlib
import importlib
import importlib.util
import sys
from pathlib import Path
import zipfile

ROOT=Path(__file__).resolve().parents[1]
SNAPSHOT=ROOT/'reports/agent3/benchmark/md-20261206-final/source-snapshot.zip'


@lru_cache(maxsize=1)
def reference_modules():
    expected=SNAPSHOT.with_suffix('.zip.sha256').read_text(encoding='ascii').split()[0]
    if hashlib.sha256(SNAPSHOT.read_bytes()).hexdigest()!=expected:
        raise ValueError('Reference source snapshot digest changed')
    folder=ROOT/'benchmark_runs/reference-f4668af/agent'
    with zipfile.ZipFile(SNAPSHOT) as archive:
        sources={Path(name).name:archive.read(name) for name in archive.namelist()
                 if name.startswith('backend/app/agent/') and name.endswith('.py')}
    sources['migrations/001.sql']=(ROOT/'backend/reference/agent_v1_001.sql').read_bytes()
    if hashlib.sha256(sources['migrations/001.sql']).hexdigest()!='79a87a7f497104a085d2e889778fb0dcc82be38ff9e3fcdb8f7f4d147da7b6e3':
        raise ValueError('Reference migration digest changed')
    for name, data in sources.items():
        path=folder/name
        if path.exists() and path.read_bytes()!=data:
            raise ValueError('Reference module changed: '+name)
        if not path.exists():
            path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(data)
    name='genescope_reference_f4668af'
    spec=importlib.util.spec_from_file_location(name,folder/'__init__.py',submodule_search_locations=[str(folder)])
    module=importlib.util.module_from_spec(spec); sys.modules[name]=module; spec.loader.exec_module(module)
    return (importlib.import_module(name+'.orchestrator').AgentOrchestrator,
            importlib.import_module(name+'.provider').OpenAICompatibleProvider)
