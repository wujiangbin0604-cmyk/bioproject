"""Verify an extracted release or the ZIP itself, including each manifest entry."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import sys
import zipfile

def verify(target):
    target=Path(target)
    if target.suffix=='.zip':
        checksum=hashlib.sha256(target.read_bytes()).hexdigest()
        expected=target.with_suffix('.zip.sha256').read_text(encoding='ascii').split()[0]
        assert checksum==expected,'ZIP checksum mismatch'
        with zipfile.ZipFile(target) as archive:
            assert archive.testzip() is None
            manifest=json.loads(archive.read('genescope3_manifest.json'))
            for name,expected in manifest['files'].items():
                part=PurePosixPath(name)
                assert not part.is_absolute() and '..' not in part.parts and ':' not in name and '\\' not in name
                assert hashlib.sha256(archive.read(name)).hexdigest()==expected,name
    else:
        manifest=json.loads((target/'genescope3_manifest.json').read_text(encoding='utf-8'))
        for name,expected in manifest['files'].items():
            path=(target/name).resolve()
            assert path.is_relative_to(target.resolve()) and not path.is_symlink(),name
            assert hashlib.sha256(path.read_bytes()).hexdigest()==expected,name
    print(json.dumps({'version':manifest['version'],'verified_files':len(manifest['files']),'target':str(target)},ensure_ascii=False))

if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    version=(root/'VERSION').read_text(encoding='utf-8').strip()
    verify(sys.argv[1] if len(sys.argv)>1 else root/'server_updates'/f'GeneScope3_Agent_v{version}.zip')
