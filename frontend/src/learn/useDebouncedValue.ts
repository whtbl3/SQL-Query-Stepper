import { useEffect, useState } from "react";

/** Delays updating a rapidly changing value (such as search input text) so filtering
 *  and list rendering only fire once typing pauses. */
export function useDebouncedValue<T>(value: T, delayMs = 150): T {
  const [debounced, setDebounced] = useState(value);

  useEffect(() => {
    const id = window.setTimeout(() => setDebounced(value), delayMs);
    return () => window.clearTimeout(id);
  }, [value, delayMs]);

  return debounced;
}
