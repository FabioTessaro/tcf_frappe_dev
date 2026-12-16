// The axe matchers of vitest-axe (tests/setup.ts) on Vitest's expect: the
// package still declares them on the old global Vi namespace.
import type { AxeMatchers } from "vitest-axe/matchers";

declare module "vitest" {
  // eslint-disable-next-line @typescript-eslint/no-empty-object-type, @typescript-eslint/no-explicit-any -- augmentation
  interface Assertion<T = any> extends AxeMatchers {}
  // eslint-disable-next-line @typescript-eslint/no-empty-object-type -- augmentation
  interface AsymmetricMatchersContaining extends AxeMatchers {}
}
