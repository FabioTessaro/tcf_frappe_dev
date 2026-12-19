// Device classes for script-driven layout (01.04): CSS reads the media queries
// itself; components that render something else on phones (a popover as a
// bottom sheet, a dialog full screen) ask here.
import type { Ref } from "vue";

import { phoneQuery } from "@shared/constants";

import { useMediaQuery } from "./useMediaQuery";

/** Below the tablet breakpoint. */
export function usePhone(): Readonly<Ref<boolean>> {
  return useMediaQuery(phoneQuery);
}

/** A pointer that hovers (mouse, trackpad): tooltips on hover, hover-to-open. */
export function useHoverPointer(): Readonly<Ref<boolean>> {
  return useMediaQuery("(hover: hover) and (pointer: fine)");
}
