import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { sha256 } from '../build-identity.mjs';
import { MAX_ASSET_BYTES } from './assets.mjs';
import { SITE } from './site.mjs';

// Twice the assets of a catalog with 2,000 sources; the manifest limit holds two such generations.
export const MAX_ASSETS = 4096;
const MAX_MANIFEST_BYTES = 4 * 1024 * 1024;
const TIMEOUT = 15_000;
const ATTEMPTS = 5;

async function publishedManifest(base) {
  if (base.href !== SITE) throw new Error('Untrusted retention origin');
  const address = new URL(`deployment-manifest.json?at=${Date.now()}`, base);
  const response = await fetch(address, { signal: AbortSignal.timeout(TIMEOUT) });
  if (response.status === 404) return null;
  if (!response.ok) throw new Error('Could not verify previous deployment');
  const raw = await response.text();
  if (raw.length > MAX_MANIFEST_BYTES) throw new Error('Oversize retention manifest');
  return JSON.parse(raw);
}

async function localManifest(dist) {
  try {
    return JSON.parse(await readFile(path.join(dist, 'deployment-manifest.json'), 'utf8'));
  } catch (error) {
    if (error.code === 'ENOENT') return null;
    throw error;
  }
}

async function download(url) {
  let reason = 'unknown';
  for (let attempt = 0; attempt < ATTEMPTS; attempt += 1) {
    try {
      const response = await fetch(url, { signal: AbortSignal.timeout(TIMEOUT) });
      if (response.ok) return Buffer.from(await response.arrayBuffer());
      reason = response.status;
      if (response.status !== 429 && response.status < 500) break;
    } catch (error) {
      reason = error.message;
    }
    await new Promise(resolve => setTimeout(resolve, 500 * 2 ** attempt));
  }
  throw new Error(`Missing previous asset (${reason}): ${url}`);
}

const isAssetPath = name => /^assets\/[A-Za-z0-9_./-]+$/.test(name) && !name.split('/').includes('..');

/** The complete asset set that an older open tab may still ask for. */
function previousAssets(manifest, buildId) {
  const valid = rows => Array.isArray(rows) && rows.length <= MAX_ASSETS;
  // Publishing the same build again must not evict the last different one.
  const rows = manifest.buildId === buildId ? manifest.retainedAssets : manifest.currentAssets;
  if (!valid(manifest.currentAssets) || !valid(rows) || !manifest.files) throw new Error('Invalid retention manifest');
  for (const name of rows) {
    if (typeof name !== 'string' || !isAssetPath(name) || !Object.hasOwn(manifest.files, name)) {
      throw new Error('Invalid retained path');
    }
  }
  return rows;
}

/**
 * Keep one previous asset set, so an entry page cached before this deployment still loads.
 * Assets whose name did not change are already part of the current set.
 */
export async function retainPrevious({ dist, buildId, current, baseURL }) {
  const base = baseURL ? new URL(baseURL) : null;
  const manifest = base ? await publishedManifest(base) : await localManifest(dist);
  const retained = new Map();
  if (!manifest) return retained;
  const local = new Map([...current.values()].map(bytes => [sha256(bytes), bytes]));
  for (const name of previousAssets(manifest, buildId)) {
    if (current.has(name)) continue;
    const expected = manifest.files[name].sha256;
    const bytes = local.get(expected)
      ?? await (base ? download(new URL(name, base)) : readFile(path.join(dist, name)));
    if (bytes.length > MAX_ASSET_BYTES || sha256(bytes) !== expected) throw new Error('Retained asset integrity mismatch');
    retained.set(name, bytes);
  }
  return retained;
}
