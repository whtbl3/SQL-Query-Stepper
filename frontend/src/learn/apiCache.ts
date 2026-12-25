/** In-memory GET cache with in-flight request deduplication so navigating back and forth
 *  between library and problem pages never fires duplicate API calls. */

interface CacheEntry<T> {
  value: T;
  expiresAt: number;
}

const cache = new Map<string, CacheEntry<unknown>>();
const inflight = new Map<string, Promise<unknown>>();

export function fetchJsonCached<T>(
  url: string,
  options?: { ttlMs?: number; fresh?: boolean; init?: RequestInit },
): Promise<T> {
  const ttlMs = options?.ttlMs ?? 120_000;
  const fresh = options?.fresh ?? false;

  if (!fresh) {
    const hit = cache.get(url);
    if (hit && hit.expiresAt > Date.now()) {
      return Promise.resolve(hit.value as T);
    }
    const pending = inflight.get(url);
    if (pending) {
      return pending as Promise<T>;
    }
  }

  const request = fetch(url, { credentials: "same-origin", ...options?.init })
    .then(async (response) => {
      if (!response.ok) {
        let message = `Request failed (${response.status})`;
        try {
          const body = (await response.json()) as { detail?: unknown };
          if (typeof body?.detail === "string") message = body.detail;
        } catch {
          // Keep default status message.
        }
        const err = new Error(message) as Error & { status?: number };
        err.status = response.status;
        throw err;
      }
      const data = (await response.json()) as T;
      cache.set(url, { value: data, expiresAt: Date.now() + ttlMs });
      return data;
    })
    .finally(() => {
      inflight.delete(url);
    });

  inflight.set(url, request);
  return request;
}

export function invalidateCache(prefix?: string): void {
  if (!prefix) {
    cache.clear();
    return;
  }
  for (const key of cache.keys()) {
    if (key.startsWith(prefix)) cache.delete(key);
  }
}
