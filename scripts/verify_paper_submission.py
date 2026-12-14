"""Verify published paper evidence with the standard library, including extracted releases."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re

ROOT = Path(__file__).resolve().parents[1]


def file_at(root: Path, relative: str) -> Path:
    part = PurePosixPath(relative)
    if part.is_absolute() or not part.parts or '..' in part.parts or ':' in relative or '\\' in relative:
        raise ValueError('Unsafe evidence path: ' + relative)
    path = root.joinpath(*part.parts)
    if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
        raise ValueError('Evidence path leaves the submission: ' + relative)
    return path


def sha(path: Path) -> str:
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def verify(root: Path = ROOT, private_dir: Path | None = None) -> dict:
    root = root.resolve()
    report = json.loads(file_at(root, 'paper/public/validation.json').read_text(encoding='utf-8'))
    require(report['schema_version'] == 2, 'Unsupported paper manifest schema')
    require(bool(report['checks']) and all(value is True for value in report['checks'].values()),
            'The recorded paper validation contains an unsuccessful check')
    require(report['check_count'] == len(report['checks']), 'Recorded check count differs')
    artifacts = report['artifacts']['public']
    paths = [item['path'] for item in artifacts]
    require(len(paths) == len(set(paths)), 'Duplicate public artifacts')
    for item in artifacts:
        path = file_at(root, item['path'])
        require(path.stat().st_size == item['bytes'], 'Artifact byte count differs: ' + item['path'])
        require(sha(path) == item['sha256'], 'Artifact SHA-256 differs: ' + item['path'])
    manuscript = file_at(root, 'paper/public/manuscript.md')
    mirror = file_at(root, 'frontend/public/research/genescope3_manuscript.md')
    require(manuscript.read_bytes() == mirror.read_bytes(), 'Platform manuscript differs from public paper')
    evidence = json.loads(file_at(root, 'paper/public/evidence_map.json').read_text(encoding='utf-8'))
    for relative, expected in evidence['sources'].items():
        require(sha(file_at(root, relative)) == expected, 'Source SHA-256 differs: ' + relative)
    manifest_path = 'paper/public/evidence/manifest.json'
    require(evidence['historical_statistics_manifest'] == manifest_path, 'Historical evidence index differs')
    manifest = json.loads(file_at(root, manifest_path).read_text(encoding='utf-8'))
    require(len(manifest['files']) == 5, 'The five historical aggregate tables are required')
    row_counts = {}
    for item in manifest['files']:
        relative = 'paper/public/evidence/' + item['path']
        require(relative in paths, 'Aggregate is missing from the artifact manifest: ' + relative)
        path = file_at(root, relative)
        raw = path.read_bytes()
        require(sha(path) == item['sha256'], 'Aggregate SHA-256 differs: ' + relative)
        require(b'\r' not in raw and not raw.startswith(b'\xef\xbb\xbf'), 'Aggregate must use UTF-8/LF: ' + relative)
        rows = list(csv.reader(io.StringIO(raw.decode('utf-8'), newline='')))
        require(bool(rows) and rows[0] == item['columns'], 'CSV columns differ: ' + relative)
        require(len(rows) - 1 == item['rows'], 'CSV row count differs: ' + relative)
        require(all(len(row) == len(rows[0]) for row in rows[1:]), 'CSV row width differs: ' + relative)
        require(re.fullmatch(r'[a-f0-9]{64}', item['source_sha256']) is not None, 'Original source digest is missing')
        row_counts[item['path']] = len(rows) - 1
    for owner in [manuscript, mirror]:
        text = owner.read_text(encoding='utf-8')
        for target in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)', text):
            if target.startswith(('https://', 'http://', '#')):
                continue
            relative = (owner.parent / target.split('#', 1)[0]).resolve().relative_to(root).as_posix()
            require(file_at(root, relative).is_file(), 'Paper link is missing: ' + relative)
    private = report['artifacts']['private_submission']
    require(all(item['published'] is False for item in private), 'Private document scope differs')
    require(report.get('submission_date') == '2026-12-14', 'Latest submission date differs')
    require(all('20261214' in item['filename'] for item in private), 'Latest private filenames differ')
    if private_dir is not None:
        for item in private:
            path = file_at(private_dir.resolve(), item['filename'])
            require(sha(path) == item['sha256'], 'Private submission SHA-256 differs: ' + item['filename'])
            require(path.stat().st_size == item['bytes'], 'Private submission byte count differs: ' + item['filename'])
    return {'status': 'passed', 'schema_version': 2, 'public_artifacts': len(artifacts),
            'source_digests': len(evidence['sources']), 'historical_csv_rows': row_counts,
            'recorded_paper_checks': report['check_count'],
            'private_artifacts_verified': len(private) if private_dir is not None else 0,
            'pages': report['pages'], 'figures': report['figures'], 'tables': report['tables'],
            'references': report['references']}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--private-dir', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = verify(args.root, args.private_dir)
    serialized = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(serialized + '\n', encoding='utf-8', newline='\n')
    print(serialized)


if __name__ == '__main__':
    main()
