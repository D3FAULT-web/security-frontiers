"""Compare both reanalysis and fresh replication to checked-in outputs."""
from pathlib import Path
from subprocess import run
from sys import executable, flags
from hashlib import sha256

if flags.optimize:
    raise RuntimeError("Run with assertions enabled")
base = Path(__file__).resolve().parent
files = [base / "results" / name for name in ("raw.csv", "summary.csv", "outcomes.svg")]
original = [p.read_bytes() for p in files]
assert sha256((base / "PROTOCOL.md").read_bytes()).hexdigest() == (base / "protocol.sha256").read_text().split()[0]
for step in (["-m", "unittest", "-v"], ["analysis.py"], ["experiment.py"], ["analysis.py"]):
    run([executable, "-E", "-B", *step], cwd=base, check=True)
    assert original == [p.read_bytes() for p in files], step
print("PASS: protocol, controls, trace oracle, summary, chart and byte-for-byte replication")
