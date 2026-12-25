import { createHash } from 'node:crypto';

export const sha256 = data => createHash('sha256').update(data).digest('hex');

// Long enough that two of a few thousand files never share a name by accident.
export const contentHash = data => sha256(data).slice(0, 12);

export const unixText = text => text.replace(/\r\n?/g, '\n');

export const hashedName = (file, hash) => file.replace(/\.([a-z0-9]+)$/i, `.${hash}.$1`);

// One value for a set of named contents, the same on Windows and Linux.
export function calculateBuildIdentity(html, entries) {
  const files = entries
    .map(([name, text]) => [name.replaceAll('\\', '/'), unixText(text)])
    .sort(([left], [right]) => (left < right ? -1 : left > right ? 1 : 0));
  return sha256(JSON.stringify([unixText(html), files])).slice(0, 16);
}
