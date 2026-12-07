#!/usr/bin/env python3
"""Check the frozen runtime baseline without modifying any application."""
import hashlib, json, plistlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1] / "localization"
meta = json.loads((ROOT / "manifest.json").read_text())
manifest = meta["files"]
actual = {p.relative_to(ROOT).as_posix() for p in (ROOT / "Contents").rglob("*") if p.is_file()}
if actual != set(manifest):
    raise SystemExit(f"Resource path mismatch: missing={set(manifest)-actual}, extra={actual-set(manifest)}")
total = 0
for path, expected in manifest.items():
    data = (ROOT / path).read_bytes()
    if hashlib.sha256(data).hexdigest() != expected["sha256"]:
        raise SystemExit(f"Hash mismatch: {path}")
    if path.endswith(".rtf"):
        if not data.startswith(b"{\\rtf1"):
            raise SystemExit(f"Not an RTF document: {path}")
        total += expected["entries"]
        continue
    parsed = plistlib.loads(data)
    if not isinstance(parsed, dict) or len(parsed) != expected["entries"]:
        raise SystemExit(f"Dictionary mismatch: {path}")
    if path.endswith(".strings") and any(not isinstance(v, str) for v in parsed.values()):
        raise SystemExit(f"Non-string value: {path}")
    total += len(parsed)
if (len(manifest), total) != (24, 840):
    raise SystemExit("Unexpected baseline totals")
print(f"PASS: {len(manifest)} files, {total} entries, all hashes match")
print(f"breakdown: {meta.get('entry_breakdown')}")
