import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_single_blocks as r

original = r.evaluate_with_baseline
def traced(*args, **kwargs):
    print('ARGC', len(args), 'KW', kwargs, flush=True)
    return original(*args, **kwargs)
r.evaluate_with_baseline = traced
sys.argv = ['run_single_blocks.py', '--train']
r.main()
