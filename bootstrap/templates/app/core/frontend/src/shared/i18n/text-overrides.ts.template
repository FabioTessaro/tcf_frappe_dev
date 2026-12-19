// The keys of the core common strings, for shared components' text
// overrides (FE-I18N-005): every leaf under `common` in the default
// language, as a dotted path ("carousel.previous", "close").
import type en from "./locales/en.json";

type Leaves<T, Prefix extends string = ""> = {
  [K in keyof T & string]: T[K] extends string ? `${Prefix}${K}` : Leaves<T[K], `${Prefix}${K}.`>;
}[keyof T & string];

/** A key under `common`, without the prefix. */
export type CommonTextKey = Leaves<(typeof en)["common"]>;

/**
 * Replacement texts for a shared component (FE-I18N-005): keys under
 * `common` within NAMESPACES (a namespace, or a single key such as
 * "close"). A text keeps the default's placeholders ("Show photo
 * {index}") and plural forms ("one | many").
 */
export type TextOverrides<Namespaces extends string> = Partial<
  Record<Extract<CommonTextKey, Namespaces | `${Namespaces}.${string}`>, string>
>;
