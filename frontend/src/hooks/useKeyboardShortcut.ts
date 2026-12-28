import { useEffect } from "react";

/** Register a global keyboard shortcut handler cleanly with optional modifier key. */
export function useKeyboardShortcut(
  key: string,
  handler: () => void,
  options: { ctrlOrMeta?: boolean; enabled?: boolean } = {}
): void {
  const { ctrlOrMeta = false, enabled = true } = options;
  useEffect(() => {
    if (!enabled) return;
    const onKeyDown = (e: KeyboardEvent) => {
      const modOk = ctrlOrMeta ? e.ctrlKey || e.metaKey : true;
      if (modOk && e.key.toLowerCase() === key.toLowerCase()) {
        e.preventDefault();
        handler();
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [key, handler, ctrlOrMeta, enabled]);
}
