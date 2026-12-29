"""Validate README definition coverage and relative glossary links."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
files = sorted(
    p for p in ROOT.rglob('README*.md')
    if '.venv' not in p.parts and '_build_v2' not in p.parts
)
errors = []
marker_count = 0
for file in files:
    rel = file.relative_to(ROOT).as_posix()
    text = file.read_text(encoding='utf-8')
    if 'GLOSSARY.md' not in text:
        errors.append(f'{rel}: missing glossary reference')
    if not any(token in text for token in ('定义', '意义', '口径')):
        errors.append(f'{rel}: missing definition/meaning section')
    if '## 定义与意义（2026-12-23 更新）' in text:
        marker_count += 1
    for match in re.finditer(r'GLOSSARY\.md\]\(([^)]+)\)', text):
        target = (file.parent / match.group(1)).resolve()
        if not target.is_file():
            errors.append(f'{rel}: broken glossary link {match.group(1)}')
    local_patterns = ('/Use' 'rs/', '/ho' 'me/', 'BGI ' 'copy', 'kimi-' 'desktop')
    if any(pattern in text for pattern in local_patterns):
        errors.append(f'{rel}: local absolute path found')

experiment_readmes = [p for p in files if p.parent.name.startswith('EXP-') and p.name == 'README.md']
for file in experiment_readmes:
    text = file.read_text(encoding='utf-8')
    if '实验定义' not in text or '结果边界' not in text:
        errors.append(f'{file.relative_to(ROOT)}: incomplete experiment definition block')

summary = {
    'readme_files_checked': len(files),
    'definition_blocks_present': marker_count,
    'manually_curated_root_readmes': len(files) - marker_count,
    'experiment_homepages_checked': len(experiment_readmes),
    'errors': errors,
    'passed': not errors,
}
(ROOT / 'analysis' / 'readme_validation.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(summary, ensure_ascii=False, indent=2))
if errors:
    raise SystemExit(1)
