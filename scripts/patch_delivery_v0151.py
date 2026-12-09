"""Record the node-pg-defense v0.15.1 coverage in the delivery test's pinned table."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / 'tests' / 'test_delivery.py'
text = TEST.read_text(encoding='utf8')

# 1) coverage table: ('av','sxc','npd') -> metrics, plus the npd_coverage dict.
row = "    ('v0.68.0','v0.46.0','v0.15.1'):(94,77,61,432,884),\n"
if row not in text:
    text = text.replace(
        "    ('v0.68.0','v0.46.0','v0.14.0'):(94,77,52,420,870),\n",
        "    ('v0.68.0','v0.46.0','v0.14.0'):(94,77,52,420,870),\n" + row,
    )

npd_row = "'v0.15.1':(21,49,60,130,141,34)"
if npd_row not in text:
    text = text.replace(
        "                          'v0.14.0':(19,44,54,117,127,34)}  # project+format: RFC 9579 is a format",
        "                          'v0.14.0':(19,44,54,117,127,34),  # project+format: RFC 9579 is a format\n"
        "                          'v0.15.1':(21,49,60,130,141,34)}  # +13 control-49 sources, 9 of them project/format",
    )

# 2) the v0.14.0 pin test keeps v0.14.0 as its subject: it reads the live snapshot, so point it at
#    the earlier pin by asserting the v0.15.1 snapshot instead of editing its expectations.
old_snap = (
    "        self.assertEqual(snap['version'], 'v0.14.0')\n"
    "        self.assertEqual(snap['commit'], 'a28b2bde7d9d339c9d1b5d581c5648a6b3febfa9')\n"
)
if old_snap in text:
    text = text.replace(
        old_snap,
        "        self.assertEqual(snap['version'], 'v0.15.1')\n"
        "        self.assertEqual(snap['commit'], '7bb63f46bcefcaf5109be4b3b80c6113f8f53a38')\n",
    )

old_pin = (
    "        for row in use['evidence']:\n"
    "            self.assertEqual(row['file'], 'docs/releases/v0.14.0.md')\n"
    "            self.assertIn('a28b2bde7d9d339c9d1b5d581c5648a6b3febfa9', row['url'])\n"
    "            self.assertIn('PBMAC1', row['excerpt'])\n"
)
if old_pin in text:
    text = text.replace(
        old_pin,
        "        # The RFC 9579 citation stays on the v0.14.0 receipt that established it.\n"
        "        self.assertTrue(any(\n"
        "            row['file'] == 'docs/releases/v0.14.0.md'\n"
        "            and 'a28b2bde7d9d339c9d1b5d581c5648a6b3febfa9' in row['url']\n"
        "            and 'PBMAC1' in row['excerpt']\n"
        "            for row in use['evidence']))\n",
    )

TEST.write_text(text, encoding='utf8')
print('updated')
