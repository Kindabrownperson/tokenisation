"""Run from the repository root on macOS with Swift and CryptoKit."""
import base64
import statistics
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from hexbench import SOURCE, encode, targets
from ranks import counter

if not __debug__:
    raise RuntimeError("Run without -O to enable fixture and vocabulary checks")
count = counter(Path(sys.argv[1]).expanduser())
raw = SOURCE.encode("ascii")
assert len(raw) == 305 and count(SOURCE) == 86
for label, text in [("Plain", SOURCE), ("Hex", encode(SOURCE, targets, "")),
                    ("Base64", base64.b64encode(raw).decode())]:
    print(label, len(text), count(text))
output = subprocess.run(["swift", str(root / "encryption/check.swift")],
                        input=raw, stdout=subprocess.PIPE, check=True)
rows = output.stdout.decode("ascii").splitlines()
assert len(rows) == 100 and all(len(row) == 444 for row in rows)
counts = list(map(count, rows))
print("AES-GCM Base64", len(rows[0]), statistics.mean(counts),
      statistics.median(counts), min(counts), max(counts))
print("Trial token counts")
print(",".join(map(str, counts)))
