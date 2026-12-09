"""The v0.15.1 coverage row pins the audit registry (published + excluded), not the published catalog."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / 'tests' / 'test_delivery.py'
text = TEST.read_text(encoding='utf8')
old = "    ('v0.68.0','v0.46.0','v0.15.1'):(94,77,52,426,876),\n"
new = "    ('v0.68.0','v0.46.0','v0.15.1'):(94,77,52,433,884),\n"
if old in text:
    text = text.replace(old, new)
    TEST.write_text(text, encoding='utf8')
    print('row fixed')
else:
    print('row already ' + ('present' if new in text else 'missing'))
