"""Read local credentials as data, with explicit environment variables taking precedence."""
import os
from pathlib import Path

NAMES = ('GENESCOPE_AGENT_PROVIDER', 'GENESCOPE_AGENT_BASE_URL', 'GENESCOPE_AGENT_MODEL',
         'GENESCOPE_AGENT_API_KEY', 'GENESCOPE_AGENT_THINKING')

def agent_settings(project=None):
    root = Path(project) if project is not None else Path(__file__).resolve().parents[3]
    path = root / '.env.agent.local'
    local = {}
    if path.is_file():
        for line in path.read_text(encoding='utf-8-sig').splitlines():
            if not line.strip() or line.lstrip().startswith('#') or '=' not in line:
                continue
            name, value = line.split('=', 1)
            name, value = name.strip(), value.strip()
            if name in NAMES:
                if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
                    value = value[1:-1]
                local[name] = value
    values = {name: os.environ.get(name, local.get(name, '')) for name in NAMES}
    values['GENESCOPE_AGENT_BASE_URL'] = values['GENESCOPE_AGENT_BASE_URL'] or 'https://api.openai.com/v1'
    values['GENESCOPE_AGENT_PROVIDER'] = values['GENESCOPE_AGENT_PROVIDER'] or ('openai' if values['GENESCOPE_AGENT_MODEL'] else 'adaptive')
    return values
