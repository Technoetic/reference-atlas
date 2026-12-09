"""Pin the v0.15.1 catalog totals in the delivery test (real counts, not guesses)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / 'tests' / 'test_delivery.py'
text = TEST.read_text(encoding='utf8')

text = text.replace(
    "    ('v0.68.0','v0.46.0','v0.15.1'):(94,77,61,432,884),\n",
    "    ('v0.68.0','v0.46.0','v0.15.1'):(94,77,52,426,876),\n",
)
text = text.replace(
    "                          'v0.15.1':(21,49,60,130,141,34)}  # +13 control-49 sources, 9 of them project/format",
    "                          'v0.15.1':(21,49,60,130,141,34)}  # +13 control-49 sources (2 paper, 1 project, 6 article, 4 format)",
)
TEST.write_text(text, encoding='utf8')
print('ok')
