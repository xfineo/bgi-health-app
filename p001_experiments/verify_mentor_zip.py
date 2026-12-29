from pathlib import Path
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile

WORKSPACE = Path(__file__).resolve().parent
ZIP = WORKSPACE / 'P001_DAY1_mentor.zip'
with tempfile.TemporaryDirectory(prefix='p001_mentor_check_', dir=WORKSPACE) as temporary:
    destination = Path(temporary)
    with zipfile.ZipFile(ZIP) as archive:
        archive.extractall(destination)
    root = destination / 'P001_DAY1_mentor'
    env = os.environ.copy()
    env['MPLCONFIGDIR'] = str(destination / '.mplconfig')

    manifest = json.loads((root / 'DELIVERY_MANIFEST.json').read_text(encoding='utf-8'))
    for record in manifest['files']:
        path = root / record['path']
        assert path.is_file(), record['path']
        with path.open('rb') as handle:
            sha = hashlib.file_digest(handle, 'sha256').hexdigest()
        assert sha == record['sha256'], record['path']

    subprocess.run([sys.executable, str(root / 'run_all.py'), '--check'], cwd=destination, env=env, check=True)
    subprocess.run([sys.executable, str(root / 'DAY 1' / 'EXP-00_env_manifest' / 'check_env.py')], cwd=destination, env=env, check=True)
    subprocess.run([sys.executable, str(root / 'analysis' / 'validate_readmes.py')], cwd=destination, env=env, check=True)
    subprocess.run([sys.executable, str(root / 'DAY 1' / 'analysis' / 'verify_cursor_updates.py')], cwd=destination, env=env, check=True)
    subprocess.run([sys.executable, str(root / 'DAY 1' / 'EXP-08_light_tuning' / 'validate_results.py')], cwd=destination, env=env, check=True)
    subprocess.run([sys.executable, str(root / 'DAY 1' / 'SYNTHESIS' / 'make_figures.py')], cwd=destination, env=env, check=True)

    expected = {
        'P001_简易汇报_v2.pptx': 28,
        'P001_实验闭环与稳健性评估_v2.pptx': 45,
        'P001_EXP00-15_SYNTHESIS_图集.pptx': 129,
    }
    for name, pages in expected.items():
        with zipfile.ZipFile(root / 'DAY 1' / 'REPORT' / name) as deck:
            slides = [part for part in deck.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml', part)]
            assert len(slides) == pages, (name, len(slides), pages)
    assert not (root / 'DAY 1' / 'analysis' / 'figure_provenance' / 'new_plot_before').exists()
    assert not (root / '一键复现.sh').exists()
    print('MENTOR_ZIP_MANIFEST=passed')
    print('MENTOR_ZIP_PATH_CHECK=passed')
    print('MENTOR_ZIP_README_CHECK=passed')
    print('MENTOR_ZIP_RESULTS_CHECK=passed')
    print('MENTOR_ZIP_SYNTHESIS_RERUN=passed')
    print('MENTOR_ZIP_PPTX_CHECK=passed')
