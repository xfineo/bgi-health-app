"""EXP-00: record environment versions and input fingerprints."""
from __future__ import annotations

import hashlib
import json
import platform
import sys
from importlib.metadata import version
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "code"))
from bootstrap import COVERAGE, DAILY, MINUTE, STUB_SLEEP

OUT = Path(__file__).resolve().parent
EXPECTED = {
    MINUTE: "6383123a3beab0b1924588a178beb0a93ba372575b03f1dfe1002c96204da4fa",
    DAILY: "1e7de019ce3b2ca6500043b8749e1664802b17eac38a8860e679f55891864ce5",
    COVERAGE: "602d884a0de76709e0d7cf3c24a2d26eeece7c7638fe59dbf91cf987f549e15a",
}


def sha256(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def main() -> None:
    rows = []
    for path, expected in EXPECTED.items():
        if not path.exists():
            raise SystemExit(f"缺少输入文件: {path}")
        digest = sha256(path)
        if digest != expected:
            raise SystemExit(f"哈希不一致: {path.name}\n期望 {expected}\n实际 {digest}")
        rows.append(f"{path.relative_to(PACKAGE)},{path.stat().st_size},{digest}")
    if not STUB_SLEEP.exists():
        raise SystemExit(f"缺少睡眠占位文件: {STUB_SLEEP}")

    env = {
        "python": platform.python_version(),
        "libraries": {k: version(k) for k in (
            "numpy", "pandas", "scikit-learn", "scipy", "matplotlib", "joblib", "threadpoolctl"
        )},
    }
    (OUT / "environment.json").write_text(json.dumps(env, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT / "input_manifest.csv").write_text("path,bytes,sha256\n" + "\n".join(rows) + "\n", encoding="utf-8")
    print("EXP-00 passed")
    print(json.dumps(env, ensure_ascii=False))


if __name__ == "__main__":
    main()
