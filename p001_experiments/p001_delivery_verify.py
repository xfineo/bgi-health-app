from pathlib import Path
import os
import subprocess
import sys
import tempfile
import zipfile

WORKSPACE = Path(__file__).resolve().parent
ZIP = WORKSPACE / 'p001_experiments.zip'

with tempfile.TemporaryDirectory(prefix='p001_delivery_check_', dir=WORKSPACE) as temporary:
    destination = Path(temporary)
    with zipfile.ZipFile(ZIP) as archive:
        archive.extractall(destination)
    root = destination / 'p001_experiments'
    assert root.is_dir()
    assert not (root / '.venv').exists(), 'Clean delivery unexpectedly contains .venv'
    env = os.environ.copy()
    env['MPLCONFIGDIR'] = str(destination / '.mplconfig')

    subprocess.run(
        ['sh', str(root / '一键复现.sh'), '--check'],
        cwd=destination, env=env, check=True,
    )
    subprocess.run(
        [sys.executable, str(root / 'DAY 1' / 'EXP-00_env_manifest' / 'check_env.py')],
        cwd=destination, env=env, check=True,
    )
    subprocess.run(
        [sys.executable, str(root / 'DAY 1' / 'EXP-08_light_tuning' / 'validate_results.py')],
        cwd=destination, env=env, check=True,
    )
    subprocess.run(
        [sys.executable, str(root / 'DAY 1' / 'analysis' / 'verify_cursor_updates.py')],
        cwd=destination, env=env, check=True,
    )
    feature_test = subprocess.run(
        [sys.executable, str(root / 'DAY 2' / 'analysis' / 'raw_feature_blocks' / 'test_feature_blocks.py')],
        cwd=destination, env=env, check=True,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding='utf-8', errors='replace',
    )
    tail = '\n'.join(feature_test.stdout.strip().splitlines()[-4:])
    print(tail)
    print('\nCLEAN_EXTRACTION_CHECK=passed')
    print('ONE_CLICK_ENTRY_CHECK=passed')
    print('DAY1_INPUT_CHECK=passed')
    print('EXP08_RESULT_CHECK=passed')
    print('CURSOR_UPDATE_CROSSCHECK=passed')
    print('DAY2_DATA_CONNECTION_CHECK=passed')
    print('LOCAL_VENV_INCLUDED=False')
