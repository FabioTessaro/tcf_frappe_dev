// A person's preferences (FE-SDK-004): splitter sizes, a side bar's width and
// open groups, panels, table layouts and sorts, the theme, a "don't ask
// again". Keys are namespaced by app and feature: `<app>.<feature>.<name>`.
//
// Scope "account" (the default) follows the person to other devices. Values
// come from the boot data (startAccountPreferences) and changes are sent in
// batches, a second after the last one and when the page is hidden. Without
// an account (a guest, Storybook) the value is kept on this device instead.
// copyToDevice also keeps a copy on the device, for the sign-in pages: the
// theme.
//
// Scope "device" stays in this browser's local storage, per user: a
// dismissed hint, "don't ask again". It may only skip a confirmation, never a
// permission check or a server-side step (FE-SDK-005).
import { getCurrentScope, onScopeDispose, ref, watch, type Ref } from "vue";

import { storageKeys } from "@shared/constants";

export type PreferenceScope = "account" | "device";

export interface PreferenceOptions<T> {
  /** "account" (default) or "device". */
  scope?: PreferenceScope;
  /** Accept a stored value (stale shapes from older versions are dropped). */
  validate?: (value: unknown) => value is T;
  /** Account scope: also keep a copy on this device, read before signing in. */
  copyToDevice?: boolean;
}

/** Sends changed preferences to the account; null removes one. */
export type SavePreferences = (
  values: Record<string, unknown>,
  options: { keepalive: boolean },
) => Promise<void>;

/** `<app>.<feature>.<name>`, as the account's store accepts them. */
const APP = /^[a-z][a-z0-9_]*$/;
const PART = /^[a-z0-9][a-z0-9_-]*$/;
const KEY_MAX = 140;
/** Wait this long after the last change before saving (ms). */
export const SAVE_DELAY = 1000;

export function isPreferenceKey(key: string): boolean {
  const [app = "", ...parts] = key.split(".");
  return (
    key.length <= KEY_MAX && parts.length >= 2 && APP.test(app) && parts.every((p) => PART.test(p))
  );
}

let account: Map<string, unknown> | null = null;
let save: SavePreferences | null = null;
let user = "";
const pending = new Map<string, unknown>();
let timer: ReturnType<typeof setTimeout> | undefined;
let stopListening: (() => void) | undefined;

// Local storage, as JSON; quietly nothing where it is blocked or full.
function readLocal(key: string): unknown {
  try {
    const raw = localStorage.getItem(key);
    return raw === null ? undefined : (JSON.parse(raw) as unknown);
  } catch {
    return undefined;
  }
}

function writeLocal(key: string, value: unknown): void {
  try {
    if (value === undefined) localStorage.removeItem(key);
    else localStorage.setItem(key, JSON.stringify(value));
  } catch {
    // Private mode or quota: the value is simply not remembered.
  }
}

/** The local storage key: per user for the device scope, shared for copies. */
function deviceKey(key: string, perUser: boolean): string {
  return perUser
    ? `${storageKeys.preferences}:${user || "guest"}:${key}`
    : `${storageKeys.preferences}:${key}`;
}

/**
 * The signed-in user's preferences from the boot data, and how to save
 * changes. Without this call (a guest) account preferences stay on the device.
 */
export function startAccountPreferences(options: {
  user: string;
  values: Record<string, unknown>;
  save: SavePreferences;
}): void {
  account = new Map(Object.entries(options.values));
  save = options.save;
  user = options.user;
  stopListening?.();
  const hidden = () => {
    if (document.visibilityState === "hidden") void flushPreferences({ keepalive: true });
  };
  const leave = () => void flushPreferences({ keepalive: true });
  document.addEventListener("visibilitychange", hidden);
  window.addEventListener("pagehide", leave);
  stopListening = () => {
    document.removeEventListener("visibilitychange", hidden);
    window.removeEventListener("pagehide", leave);
  };
}

/** Send the changes waiting for the delay now. */
export async function flushPreferences({ keepalive = false } = {}): Promise<void> {
  clearTimeout(timer);
  timer = undefined;
  if (!save || pending.size === 0) return;
  const values = Object.fromEntries(pending);
  pending.clear();
  try {
    await save(values, { keepalive });
  } catch {
    // Not saved: kept for the next change, unless a newer value replaced it.
    for (const [key, value] of Object.entries(values))
      if (!pending.has(key)) pending.set(key, value);
  }
}

/** No account, nothing pending (tests, sign-out). */
export function resetPreferences(): void {
  clearTimeout(timer);
  timer = undefined;
  pending.clear();
  stopListening?.();
  stopListening = undefined;
  account = null;
  save = null;
  user = "";
}

function checked(key: string): boolean {
  if (isPreferenceKey(key)) return true;
  if (import.meta.env.DEV) console.warn(`Preference key "${key}" is not <app>.<feature>.<name>`);
  return false;
}

/** The stored value of KEY, or undefined when none is stored or acceptable. */
export function readPreference<T>(key: string, options: PreferenceOptions<T> = {}): T | undefined {
  if (!checked(key)) return undefined;
  const ok = (value: unknown): value is T =>
    value !== undefined && value !== null && (!options.validate || options.validate(value));
  if (options.scope === "device") {
    const value = readLocal(deviceKey(key, true));
    return ok(value) ? value : undefined;
  }
  const value = account?.get(key);
  if (ok(value)) return value;
  // No account, or nothing on it yet: the device's copy.
  if (account === null || options.copyToDevice) {
    const copy = readLocal(deviceKey(key, false));
    if (ok(copy)) return copy;
  }
  return undefined;
}

/** Store VALUE under KEY; undefined removes it. */
export function writePreference<T>(
  key: string,
  value: T | undefined,
  options: PreferenceOptions<T> = {},
): void {
  if (!checked(key)) return;
  if (options.scope === "device") {
    writeLocal(deviceKey(key, true), value);
    return;
  }
  if (account === null || options.copyToDevice) writeLocal(deviceKey(key, false), value);
  if (account === null) return;
  if (value === undefined) account.delete(key);
  else account.set(key, value);
  pending.set(key, value ?? null);
  clearTimeout(timer);
  timer = setTimeout(() => void flushPreferences(), SAVE_DELAY);
}

/** Forget the device preferences whose key starts with PREFIX, for every user. */
export function forgetDevicePreferences(prefix: string): void {
  try {
    for (const stored of Object.keys(localStorage)) {
      const rest = stored.startsWith(`${storageKeys.preferences}:`)
        ? stored.slice(storageKeys.preferences.length + 1)
        : undefined;
      if (rest !== undefined && rest.slice(rest.indexOf(":") + 1).startsWith(prefix))
        localStorage.removeItem(stored);
    }
  } catch {
    // Nothing stored.
  }
}

/**
 * A ref kept as the preference KEY; FALLBACK when nothing is stored. Without
 * a key (the component was given none) it is a plain ref: nothing is kept.
 */
export function usePreference<T>(
  key: string | undefined,
  fallback: T,
  options: PreferenceOptions<T> = {},
): Ref<T> {
  const state = ref(
    key === undefined ? fallback : (readPreference(key, options) ?? fallback),
  ) as Ref<T>;
  if (key === undefined) return state;
  const stop = watch(state, (value) => writePreference(key, value, options), { deep: true });
  if (getCurrentScope()) onScopeDispose(stop);
  return state;
}
