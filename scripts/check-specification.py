"""Validate the tracked specification snapshot, not nonexistent runtime code."""
from pathlib import Path
import re
import subprocess

root = Path(__file__).resolve().parent.parent
paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode().split("\0")
for name in ("README.md", "CHANGELOG.md", "LICENSE"):
    assert name in paths, f"Missing tracked {name}"
    assert (root / name).read_text(encoding="utf-8").strip(), f"Empty {name}"
assert (root / "README.md").read_text().startswith("# " + root.name) or "# mytop-" in (root / "README.md").read_text()
documents = [root / name for name in paths if name.endswith(".md")]
for path in documents:
    text = path.read_text(encoding="utf-8")
    assert text.strip() and "\x00" not in text, f"Invalid text: {path}"
    for target in re.findall(r"!?(?:\[[^\]]*\])\(([^)\s]+)\)", text):
        if ":" in target or target.startswith(("#", "/")):
            continue
        target = target.split("#", 1)[0]
        assert not target or (path.parent / target).exists(), f"Broken local reference: {path}: {target}"
print(f"Validated {len(documents)} tracked documentation files and license; no runtime implementation claimed.")
