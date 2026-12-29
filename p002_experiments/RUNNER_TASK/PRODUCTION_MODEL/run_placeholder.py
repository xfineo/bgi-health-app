"""Run the placeholder pipeline without installing the package."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from runner_model.demo import main

if __name__ == "__main__":
    main()
