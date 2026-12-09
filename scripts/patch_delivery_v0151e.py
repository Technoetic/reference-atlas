"""The 'every citation moved with the snapshot pin' check follows the current pin, not v0.14.0."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / 'tests' / 'test_delivery.py'
text = TEST.read_text(encoding='utf8')
old = (
    "        # Every earlier node-pg-defense citation moved with the snapshot pin.\n"
    "        for source in catalog['sources']:\n"
    "            for use in source['uses']:\n"
    "                if use['plugin'] != 'node-pg-defense':\n"
    "                    continue\n"
    "                for row in use['evidence']:\n"
    "                    self.assertIn('a28b2bde7d9d339c9d1b5d581c5648a6b3febfa9', row['url'])\n"
)
new = (
    "        # Every node-pg-defense citation moved with the snapshot pin (docs rows) or records a\n"
    "        # release receipt; both are bound to the currently pinned commit.\n"
    "        pin = snap['commit']\n"
    "        for source in catalog['sources']:\n"
    "            for use in source['uses']:\n"
    "                if use['plugin'] != 'node-pg-defense':\n"
    "                    continue\n"
    "                for row in use['evidence']:\n"
    "                    self.assertIn(pin, row['url'])\n"
)
if old in text:
    text = text.replace(old, new)
    TEST.write_text(text, encoding='utf8')
    print('updated')
else:
    print('anchor missing')
