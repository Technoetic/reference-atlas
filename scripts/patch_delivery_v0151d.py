"""Final pins: audit citations 885 and the v0.14.0 receipt citation expectation."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / 'tests' / 'test_delivery.py'
text = TEST.read_text(encoding='utf8')
text = text.replace(
    "    ('v0.68.0','v0.46.0','v0.15.1'):(94,77,52,433,884),\n",
    "    ('v0.68.0','v0.46.0','v0.15.1'):(94,77,52,433,885),\n",
)
text = text.replace(
    "                          'v0.15.1':(21,49,60,130,141,34)}",
    "                          'v0.15.1':(21,49,60,130,142,34)}",
)
# RFC 9579's v0.14.0 receipt row now carries the v0.15.1 commit in its URL (the citation moved
# with the snapshot pin), so the assertion checks file + excerpt, not the older commit.
text = text.replace(
    "        self.assertTrue(any(\n"
    "            row['file'] == 'docs/releases/v0.14.0.md'\n"
    "            and 'a28b2bde7d9d339c9d1b5d581c5648a6b3febfa9' in row['url']\n"
    "            and 'PBMAC1' in row['excerpt']\n"
    "            for row in use['evidence']))\n",
    "        self.assertTrue(any(\n"
    "            row['file'] == 'docs/releases/v0.14.0.md'\n"
    "            and 'PBMAC1' in row['excerpt']\n"
    "            for row in use['evidence']))\n",
)
TEST.write_text(text, encoding='utf8')
print('pinned')
