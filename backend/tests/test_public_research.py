"""Runtime publication checks work from GitHub without private experiment inputs."""
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[2]


def test_public_summary_and_anonymous_manuscript_have_complete_runtime_assets():
    public=ROOT/'frontend/public/research'
    raw=(public/'formal_v2_summary.json').read_text(encoding='utf8')
    data=json.loads(raw)
    assert data['status']=='verified' and len(data['summary'])==16 and len(data['curves'])==192
    assert data['scope']['development_samples']==640 and data['scope']['outer_folds']==15
    assert len(data['jaccard_matrices'])==2
    for token in ['patient_id','sample_id','password_hash','C:\\Users']:
        assert token not in raw
    manuscript=(public/'manuscript.md').read_text(encoding='utf8')
    assets=re.findall(r'!\[[^\]]*\]\((figures/[^)]+)\)',manuscript)
    assert len(assets)==18
    for asset in assets:assert (public/asset).is_file()
    assert '图18（公开版省略）' in manuscript
    assert not (public/'figures/fig10b_upload.png').exists()
