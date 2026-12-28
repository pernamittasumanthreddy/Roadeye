/** Safe typed localStorage helpers resistant to private-browsing quota errors. */

export function readStorageJson<T>(key: string, fallback: T): T {
  try {
    const raw = localStorage.getItem(key);
    return raw ? (JSON.parse(raw) as T) : fallback;
  } catch {
    return fallback;
  }
}

export function writeStorageJson<T>(key: string, value: T): boolean {
  try {
    localStorage.setItem(key, JSON.stringify(value));
    return true;
  } catch {
    return false;
  }
}

export function removeStorageKey(key: string): void {
  try {
    localStorage.removeItem(key);
  } catch {
    // ignore storage removal errors
  }
}
