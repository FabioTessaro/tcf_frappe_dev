// Whether the user asked for reduced motion (01.13.1): no movement, only the
// end state; durations are already 0 ms in CSS, this is for script-driven
// motion.
import type { Ref } from "vue";

import { useMediaQuery } from "./useMediaQuery";

export function useReducedMotion(): Readonly<Ref<boolean>> {
  return useMediaQuery("(prefers-reduced-motion: reduce)");
}
