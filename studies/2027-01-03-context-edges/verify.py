import sys
import xml.etree.ElementTree as ET
from pathlib import Path
import analyze

root = Path(sys.argv[1])
decisions = []
for folder in [root/'original', root]:
    data = analyze.compute(folder)
    for name, value in data.items():
        assert (folder/name).read_text() == value, name
    ET.fromstring(data['edges.svg'])
    decisions.append(data['verdict.txt'].splitlines()[0])
overall = next(d for d in ('REJECT', 'INCONCLUSIVE', 'CONDITIONAL', 'ADOPT') if d in decisions)
print('Joint decision:', overall)
if root == Path('results'):
    assert overall == 'INCONCLUSIVE'
    assert overall in Path('decision.md').read_text()
