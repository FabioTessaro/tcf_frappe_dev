// Whether a media query matches, kept current while the calling scope lives
// (a component, a store). False where matchMedia does not exist.
import { getCurrentScope, onScopeDispose, readonly, ref, type Ref } from "vue";

export function useMediaQuery(query: string): Readonly<Ref<boolean>> {
  if (typeof window === "undefined" || typeof window.matchMedia !== "function")
    return readonly(ref(false));
  const list = window.matchMedia(query);
  const matches = ref(list.matches);
  const update = (event: MediaQueryListEvent) => (matches.value = event.matches);
  list.addEventListener("change", update);
  if (getCurrentScope()) onScopeDispose(() => list.removeEventListener("change", update));
  return readonly(matches);
}
