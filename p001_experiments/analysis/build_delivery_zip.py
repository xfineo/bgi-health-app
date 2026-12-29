"""Audit local-path leakage and build a portable p001_experiments.zip."""
from pathlib import Path
import hashlib
import json
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT.parent / 'p001_experiments.zip'
MANIFEST = ROOT / 'DELIVERY_MANIFEST.json'
EXCLUDED_PARTS = {'.venv', '.mplconfig', '__pycache__', '.git'}
EXCLUDED_FILES = {'.DS_Store', 'reproduction.log', 'DELIVERY_MANIFEST.json'}
TEXT_SUFFIXES = {'.py', '.md', '.txt', '.json', '.csv', '.log', '.sh', '.command', '.bat', '.yaml', '.yml'}
LOCAL_PATH_PATTERNS = [
    re.compile(r'/Users/'), re.compile(r'/home/'), re.compile(r'BGI copy'),
    re.compile(r'kimi-desktop'), re.compile(r'/var/folders'), re.compile(r'(?<![A-Za-z0-9])[A-Za-z]:\\'),
]


def included_files():
    return sorted(
        path for path in ROOT.rglob('*')
        if path.is_file()
        and not any(part in EXCLUDED_PARTS for part in path.relative_to(ROOT).parts)
        and path.name not in EXCLUDED_FILES
        and path.suffix != '.pyc'
    )


def audit_paths(files):
    findings = []
    for path in files:
        if path.resolve() == Path(__file__).resolve():
            continue  # The detector's own patterns are not leaked runtime paths.
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        with path.open('r', encoding='utf-8-sig', errors='replace') as handle:
            for line_number, line in enumerate(handle, 1):
                if any(pattern.search(line) for pattern in LOCAL_PATH_PATTERNS):
                    findings.append(f'{path.relative_to(ROOT)}:{line_number}')
                    if len(findings) >= 20:
                        return findings
    return findings


def digest(path):
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def main():
    files = included_files()
    findings = audit_paths(files)
    if findings:
        raise SystemExit('发现本机路径，停止打包：\n' + '\n'.join(findings))
    records = []
    for path in files:
        records.append({
            'path': path.relative_to(ROOT).as_posix(),
            'bytes': path.stat().st_size,
            'sha256': digest(path),
        })
    MANIFEST.write_text(json.dumps({
        'project': 'P001 portable experiment delivery',
        'python': '3.12',
        'file_count': len(records),
        'total_bytes': sum(record['bytes'] for record in records),
        'path_audit': 'no local absolute paths found in text files',
        'files': records,
    }, ensure_ascii=False, indent=2), encoding='utf-8')
    files.append(MANIFEST)

    temporary = TARGET.with_suffix('.zip.tmp')
    with zipfile.ZipFile(temporary, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in files:
            archive.write(path, (Path(ROOT.name) / path.relative_to(ROOT)).as_posix())
    with zipfile.ZipFile(temporary) as archive:
        bad = archive.testzip()
        if bad:
            raise SystemExit(f'ZIP CRC 校验失败：{bad}')
        archived_names = archive.namelist()
        if any(name.startswith('p001_experiments/.venv/') for name in archived_names):
            raise SystemExit('ZIP 错误包含 .venv')
    temporary.replace(TARGET)
    print(json.dumps({
        'zip': TARGET.name,
        'files': len(files),
        'zip_bytes': TARGET.stat().st_size,
        'local_path_findings': len(findings),
        'crc_check': 'passed',
        'venv_included': False,
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
