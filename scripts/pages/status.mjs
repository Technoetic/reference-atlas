import { readFile } from 'node:fs/promises';
import { PLUGINS } from '../../src/core/plugins.mjs';

const VERSION = /^v\d+\.\d+\.\d+(?:-[a-z0-9.]+)?$/i;

export function cleanStatus(value) {
  const checked = value?.checkedAt;
  if (typeof checked !== 'string' || !/^\d{4}-\d{2}-\d{2}T/.test(checked) || Number.isNaN(Date.parse(checked))) {
    throw new Error('checkedAt is not a date');
  }
  const rows = Object.entries(value.repositories ?? {});
  if (!rows.length) throw new Error('repositories is empty');
  const repositories = {};
  for (const [plugin, row] of rows) {
    const { pinned, latest, behind } = row ?? {};
    if (!Object.hasOwn(PLUGINS, plugin)) throw new Error(`unknown repository ${plugin}`);
    if (!VERSION.test(pinned) || !VERSION.test(latest) || typeof behind !== 'boolean') {
      throw new Error(`invalid row for ${plugin}`);
    }
    repositories[plugin] = { pinned, latest, behind };
  }
  return { checkedAt: checked, repositories };
}

// The file is a courtesy to readers. Without a sound one the site is still complete.
export async function readStatus(file) {
  if (!file) return { note: 'not requested' };
  try {
    return { note: 'included', value: cleanStatus(JSON.parse(await readFile(file, 'utf8'))) };
  } catch (error) {
    return { note: error.code === 'ENOENT' ? 'file not found' : `left out: ${error.message}` };
  }
}
