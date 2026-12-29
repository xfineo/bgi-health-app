"""Portable P001 delivery entry: create an environment and reproduce DAY 1 + DAY 2."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
VENV = ROOT / '.venv'
REQUIREMENTS = ROOT / 'requirements.txt'
DAY1 = ROOT / 'DAY 1'
DAY2_RUN = ROOT / 'DAY 2' / 'run_all.py'
LOG_PATH = ROOT / 'reproduction.log'


def venv_python() -> Path:
    return VENV / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')


def check_layout() -> None:
    """Validate the portable directory tree and compile scripts without running training."""
    required = [
        REQUIREMENTS,
        DAY1 / 'run_all.py',
        DAY1 / 'data' / 'minute_hr_activity.csv',
        DAY1 / 'data' / 'daily_features.csv',
        DAY1 / 'code' / 'bootstrap.py',
        DAY1 / 'archive' / 'v1' / 'task_1' / 'model_running.joblib',
        DAY1 / 'SYNTHESIS' / 'make_figures.py',
        DAY1 / 'EXP-07_strong_baselines' / 'README.md',
        DAY1 / 'EXP-08_light_tuning' / 'run_tuning.py',
        ROOT / 'GLOSSARY.md',
        ROOT / 'analysis' / 'update_readmes.py',
        ROOT / 'analysis' / 'validate_readmes.py',
        DAY2_RUN,
        ROOT / 'DAY 2' / 'EXP-16_block_contract' / 'run_contract.py',
        ROOT / 'DAY 2' / 'code' / 'feature_blocks.py',
    ]
    missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
    if missing:
        raise SystemExit('交付包缺少必要文件：\n- ' + '\n- '.join(missing))
    scripts = [
        path for path in ROOT.rglob('*.py')
        if '.venv' not in path.parts and '__pycache__' not in path.parts
    ]
    for path in scripts:
        source = path.read_text(encoding='utf-8-sig')
        compile(source, str(path.relative_to(ROOT)), 'exec')
    print(f'路径与脚本检查通过：{len(required)} 个必要文件，{len(scripts)} 个 Python 脚本。')
    print('未启动训练。去掉 --check 即可自动建环境并复现。')


def run_logged(command: list[str], cwd: Path, env: dict[str, str], log) -> None:
    printable = ' '.join(f'"{part}"' if ' ' in part else part for part in command)
    line = f'\n===== {printable} =====\n'
    print(line, end='', flush=True)
    log.write(line)
    log.flush()
    process = subprocess.Popen(
        command, cwd=cwd, env=env,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding='utf-8', errors='replace', bufsize=1,
    )
    assert process.stdout is not None
    for output_line in process.stdout:
        print(output_line, end='', flush=True)
        log.write(output_line)
    process.wait()
    if process.returncode:
        raise subprocess.CalledProcessError(process.returncode, command)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only', choices=('all', 'day1', 'day2'), default='all',
                        help='Choose which day to reproduce; default: all.')
    parser.add_argument('--skip-install', action='store_true',
                        help='Reuse .venv without reinstalling pinned dependencies.')
    parser.add_argument('--check', action='store_true',
                        help='Check portable paths and Python syntax without training or environment setup.')
    args = parser.parse_args()

    if sys.version_info[:2] != (3, 12):
        raise SystemExit(
            f'需要 Python 3.12，当前是 {sys.version.split()[0]}。\n'
            '请先安装 Python 3.12，再重新运行一键入口。'
        )
    if args.check:
        check_layout()
        return

    python = venv_python()
    env = os.environ.copy()
    env['MPLCONFIGDIR'] = str(ROOT / '.mplconfig')
    env['PYTHONHASHSEED'] = '42'
    Path(env['MPLCONFIGDIR']).mkdir(parents=True, exist_ok=True)

    with LOG_PATH.open('w', encoding='utf-8') as log:
        try:
            if not python.is_file():
                run_logged([sys.executable, '-m', 'venv', str(VENV)], ROOT, env, log)
            if not args.skip_install:
                run_logged([
                    str(python), '-m', 'pip', 'install',
                    '--disable-pip-version-check', '-r', str(REQUIREMENTS),
                ], ROOT, env, log)
            if args.only in ('all', 'day1'):
                run_logged([str(python), str(DAY1 / 'run_all.py')], ROOT, env, log)
            if args.only in ('all', 'day2'):
                run_logged([str(python), str(DAY2_RUN)], ROOT, env, log)
        except subprocess.CalledProcessError as exc:
            message = (
                f'\n运行失败，退出码 {exc.returncode}。请查看 reproduction.log 的最后一段。\n'
                '路径无需手工修改；若失败发生在依赖安装阶段，请检查网络和 Python 3.12。'
            )
            print(message, flush=True)
            log.write(message + '\n')
            raise SystemExit(exc.returncode) from exc

    print('\n全部完成。')
    print('DAY 1：DAY 1/SYNTHESIS/figures/ 与各 EXP 目录')
    print('DAY 2：DAY 2/README.md、EXP-16_block_contract/ 与 SYNTHESIS/figures/')
    print('完整日志：reproduction.log')


if __name__ == '__main__':
    main()
