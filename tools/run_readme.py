"""Run every Python example of both READMEs with the installed package."""
import re
from pathlib import Path

import tirig

ROOT = Path(__file__).resolve().parents[1]
BLOCK = re.compile(r"^```python\n(.*?)^```$", re.DOTALL | re.MULTILINE)

print(f"tirig {tirig.__version__} from {Path(tirig.__file__).parent}")
for name in ("README.md", "README.tr.md"):
    examples = BLOCK.findall((ROOT / name).read_text(encoding="utf-8"))
    if not examples:
        raise SystemExit(f"{name}: no Python example found")
    for number, code in enumerate(examples, 1):
        print(f"{name}, example {number}:")
        exec(compile(code, f"{name} example {number}", "exec"), {"__name__": "__main__"})
