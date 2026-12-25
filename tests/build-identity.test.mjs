import test from 'node:test';
import assert from 'node:assert/strict';
import { calculateBuildIdentity, hashedName } from '../scripts/build-identity.mjs';

test('Windows/CRLF and Linux/LF produce the same public build identity', () => {
  const windows = calculateBuildIdentity('<html>\r\nA</html>', [['src\\app.mjs', 'line1\r\nline2'], ['styles\\main.css', 'body{}\r\n']]);
  const linux = calculateBuildIdentity('<html>\nA</html>', [['styles/main.css', 'body{}\n'], ['src/app.mjs', 'line1\nline2']]);
  assert.equal(windows, linux);
  assert.match(windows, /^[a-zA-Z0-9._-]{1,120}$/, 'the running app refuses any other form');
});

test('a changed entry page, file or file name creates a different identity', () => {
  const identities = [
    calculateBuildIdentity('A', [['src/app.mjs', 'a']]),
    calculateBuildIdentity('B', [['src/app.mjs', 'a']]),
    calculateBuildIdentity('A', [['src/app.mjs', 'b']]),
    calculateBuildIdentity('A', [['src/other.mjs', 'a']]),
  ];
  assert.equal(new Set(identities).size, identities.length);
});

test('the hash goes before the extension of names that contain dots', () => {
  assert.equal(hashedName('media/cards/card-1.v2.webp', 'abc'), 'media/cards/card-1.v2.abc.webp');
});
