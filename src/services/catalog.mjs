import { leaveOutUnknown, validateCatalog } from '../core/validation.mjs';

const pause = ms => new Promise(resolve => setTimeout(resolve, ms));
class PermanentError extends Error {}

// The list is drawn from a light index; quotations live in the full catalog,
// which is read at most once per page.
export class CatalogService {
  constructor({
    baseURL = document.baseURI,
    dataId = document.querySelector('meta[name="data-id"]')?.content,
    fetcher = fetch, timeoutMs = 12000, retryMs = 800,
  } = {}) {
    Object.assign(this, { baseURL, timeoutMs, retryMs });
    this.dataId = dataId && dataId !== '__DATA_ID__' ? dataId : null;
    this.fetcher = fetcher.bind(globalThis);
    this.abort = new AbortController();
    this.full = null;
  }

  // An unbuilt checkout has no index, so it draws the full catalog directly.
  load() {
    return this.dataId ? this.catalog('data/index.json') : this.details();
  }

  details() {
    this.full ??= this.catalog('data/catalog.json').catch(error => {
      this.full = null;
      throw error;
    });
    return this.full;
  }

  async catalog(path) {
    const url = new URL(path, this.baseURL);
    url.search = this.dataId ? `?v=${encodeURIComponent(this.dataId)}` : '';
    const read = () => this.request(url).then(leaveOutUnknown).then(validateCatalog);
    try {
      return await read();
    } catch (error) {
      if (this.abort.signal.aborted || error instanceof PermanentError) throw error;
      await pause(this.retryMs);
      return read();
    }
  }

  // Written at deploy time; absence only means the check has not run.
  async status() {
    try {
      const status = await this.request(new URL('status.json', this.baseURL));
      return status?.repositories ? status : null;
    } catch {
      return null;
    }
  }

  async request(url) {
    const signal = AbortSignal.any([this.abort.signal, AbortSignal.timeout(this.timeoutMs)]);
    let response;
    try {
      response = await this.fetcher(url, { signal });
      if (response.ok) return await response.json();
    } catch (error) {
      if (this.abort.signal.aborted) throw error;
      if (signal.aborted) throw new Error('응답이 늦어지고 있습니다. 연결을 확인하고 다시 시도해 주세요.');
      if (error instanceof SyntaxError) throw new Error('목록 파일이 온전하지 않습니다. 잠시 뒤 다시 시도해 주세요.');
      throw new Error('서버에 연결하지 못했습니다. 인터넷 연결을 확인해 주세요.');
    }
    const message = `목록을 가져오지 못했습니다. (HTTP ${response.status})`;
    throw response.status >= 500 || response.status === 429 ? new Error(message) : new PermanentError(message);
  }

  destroy() { this.abort.abort(); }
}
