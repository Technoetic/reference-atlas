const EVERY = 60_000;

// Watches for a newer deployment in the background. Nothing on screen ever
// waits for it: a move between screens only asks what is already known.
export class VersionService {
  constructor({
    baseURL = document.baseURI,
    loadedBuild = document.querySelector('meta[name="build-id"]')?.content || '',
    onChange = () => {}, fetcher = fetch, timeoutMs = 4500,
    go = (url, replace) => (replace ? location.replace(url) : location.assign(url)),
  } = {}) {
    Object.assign(this, { baseURL, onChange, timeoutMs, go });
    this.loadedBuild = loadedBuild === '__BUILD_ID__' ? '' : loadedBuild;
    this.fetcher = fetcher.bind(globalThis);
    // A cached page can come back old even after asking for the new build.
    // Asking for the same one again would reload on every move.
    this.requested = new URL(globalThis.location?.href ?? baseURL).searchParams.get('_build');
    this.pending = null;
    this.inflight = null;
    this.listeners = new AbortController();
  }

  // Resolves to 'current', 'pending', 'unavailable' or, without a build, 'source'.
  check() {
    if (!this.loadedBuild) return Promise.resolve('source');
    this.inflight ??= this.read().finally(() => { this.inflight = null; });
    return this.inflight;
  }

  async read() {
    try {
      const url = new URL('version.json', this.baseURL);
      url.searchParams.set('_at', String(Date.now()));
      const response = await this.fetcher(url, { cache: 'no-store', signal: AbortSignal.timeout(this.timeoutMs) });
      const { buildId } = response.ok ? await response.json() : {};
      if (typeof buildId !== 'string' || !/^[\w.-]{1,120}$/.test(buildId)) return 'unavailable';
      this.pending = buildId === this.loadedBuild ? null : buildId;
      this.onChange(this.pending);
      return this.pending ? 'pending' : 'current';
    } catch {
      return 'unavailable';
    }
  }

  // Opens the target as a new document if a newer build is already known.
  // Returns false when the running page should draw it instead.
  leave(target, { replace = false, force = false } = {}) {
    if (!this.pending || (this.pending === this.requested && !force)) return false;
    const url = new URL(target, this.baseURL);
    url.searchParams.set('_build', this.pending);
    this.go(url.href, replace);
    return true;
  }

  attach(win = window, doc = document) {
    const options = { signal: this.listeners.signal };
    const check = () => { if (doc.visibilityState !== 'hidden') this.check(); };
    for (const type of ['focus', 'pageshow']) win.addEventListener(type, check, options);
    doc.addEventListener('visibilitychange', check, options);
    const timer = setInterval(check, EVERY);
    this.listeners.signal.addEventListener('abort', () => clearInterval(timer));
    check();
  }

  destroy() { this.listeners.abort(); }
}
