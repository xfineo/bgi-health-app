"""Build the concise but reproducible P001 DAY 1 mentor delivery ZIP."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile

PROJECT = Path(__file__).resolve().parents[1]
SOURCE = PROJECT
WORKSPACE = PROJECT.parent
DAY1 = SOURCE / 'DAY 1'
TARGET = WORKSPACE / 'P001_DAY1_mentor'
ZIP = WORKSPACE / 'P001_DAY1_mentor.zip'
CACHE = {'__pycache__', '.DS_Store', '.pytest_cache'}


def ignore_names(path, names):
    ignored = set(CACHE.intersection(names))
    for name in names:
        if name.endswith(('.pyc', '.log')):
            ignored.add(name)
        if name == 'model_validation_fit.joblib':
            ignored.add(name)
        if name == 'model.joblib' and 'EXP-15_classical_models' not in path:
            ignored.add(name)
        if name == 'selected_model.joblib':
            ignored.add(name)
    return ignored


def copy(relative, ignore=None):
    src = DAY1 / relative
    dst = TARGET / 'DAY 1' / relative
    if src.is_dir():
        shutil.copytree(src, dst, ignore=ignore, dirs_exist_ok=True)
    else:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def main():
    (TARGET / 'analysis').mkdir(parents=True, exist_ok=True)
    (TARGET / 'DAY 1').mkdir(parents=True, exist_ok=True)
    for name in ('GLOSSARY.md', 'requirements.txt'):
        shutil.copy2(SOURCE / name, TARGET / name)
    for name in ('update_readmes.py', 'validate_readmes.py'):
        shutil.copy2(SOURCE / 'analysis' / name, TARGET / 'analysis' / name)
    (TARGET / 'DAY 1' / 'analysis').mkdir(parents=True, exist_ok=True)
    shutil.copy2(DAY1 / 'analysis' / 'verify_cursor_updates.py', TARGET / 'DAY 1' / 'analysis' / 'verify_cursor_updates.py')
    misplaced = TARGET / 'analysis' / 'verify_cursor_updates.py'
    if misplaced.exists():
        misplaced.unlink()

    run_all = (SOURCE / 'run_all.py').read_text(encoding='utf-8')
    replacements = {
        'DAY 1 + DAY 2': 'DAY 1',
        "DAY2_RUN = ROOT / 'DAY 2' / 'run_all.py'\n": '',
        '        DAY2_RUN,\n': '',
        "        ROOT / 'DAY 2' / 'EXP-16_block_contract' / 'run_contract.py',\n": '',
        "        ROOT / 'DAY 2' / 'code' / 'feature_blocks.py',\n": '',
        "choices=('all', 'day1', 'day2')": "choices=('all', 'day1')",
        "            if args.only in ('all', 'day2'):\n                run_logged([str(python), str(DAY2_RUN)], ROOT, env, log)\n": '',
        "    print('DAY 2：DAY 2/README.md、EXP-16_block_contract/ 与 SYNTHESIS/figures/')\n": '',
        '一键入口': '命令行入口',
    }
    for old, new in replacements.items():
        if old not in run_all:
            raise RuntimeError(f'run_all replacement not found: {old}')
        run_all = run_all.replace(old, new)
    (TARGET / 'run_all.py').write_text(run_all, encoding='utf-8')

    for rel in ('README.md', 'log_v1.md', 'write_readmes.py', 'write_followup_readmes.py', 'run_all.py'):
        copy(rel)
    for rel in ('code', 'data', 'archive', 'manifests', 'SYNTHESIS'):
        copy(rel, ignore_names)
    for exp in sorted(DAY1.glob('EXP-*')):
        if exp.name == 'EXP-03_06_stability':
            continue
        copy(exp.name, ignore_names)

    for name in (
        'P001_简易汇报_v2.pptx',
        'P001_实验闭环与稳健性评估_v2.pptx',
        'P001_EXP00-15_SYNTHESIS_图集.pptx',
        '_build_v2/experiment_content.py',
    ):
        copy(f'REPORT/{name}')
    for name in (
        'figure_provenance.csv', 'summary.json', 'regeneration_comparison.csv',
        'pixel_comparison.csv', 'result_table_comparison.csv',
        'new_plot_hash_comparison.csv', 'new_plot_pixel_comparison.csv',
    ):
        copy(f'PROVENANCE/{name}')

    files = sorted(p for p in TARGET.rglob('*') if p.is_file() and p.name != 'DELIVERY_MANIFEST.json')
    records = []
    for path in files:
        with path.open('rb') as handle:
            sha = hashlib.file_digest(handle, 'sha256').hexdigest()
        records.append({'path': path.relative_to(TARGET).as_posix(), 'bytes': path.stat().st_size, 'sha256': sha})
    (TARGET / 'DELIVERY_MANIFEST.json').write_text(json.dumps({
        'package': 'P001 DAY 1 mentor delivery',
        'file_count': len(records),
        'total_bytes': sum(row['bytes'] for row in records),
        'files': records,
    }, ensure_ascii=False, indent=2), encoding='utf-8')
    files.append(TARGET / 'DELIVERY_MANIFEST.json')
    temporary = ZIP.with_suffix('.zip.tmp')
    with zipfile.ZipFile(temporary, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in files:
            archive.write(path, (Path(TARGET.name) / path.relative_to(TARGET)).as_posix())
    with zipfile.ZipFile(temporary) as archive:
        assert archive.testzip() is None
    temporary.replace(ZIP)
    print(json.dumps({
        'zip': str(ZIP), 'files': len(files), 'zip_bytes': ZIP.stat().st_size,
        'uncompressed_bytes': sum(path.stat().st_size for path in files),
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
