// Toasts (09.02): short notices shown by the app's one ToastRegion
// (feedback), newest first. Life by severity: success and info 5 s, 10 s with
// an action (time to reach Undo), warning 8 s, error sticky until closed; any
// toast can be made sticky. Life pauses on hover and focus (the region).
import { shallowReactive } from "vue";

export type ToastSeverity = "success" | "info" | "warning" | "danger";

export interface ToastAction {
  label: string;
  /** Runs, then the toast closes. */
  run: () => void;
}

export interface ToastOptions {
  severity?: ToastSeverity;
  /** One line: what happened. */
  summary: string;
  detail?: string;
  /** Up to two short verbs: View, Undo, Retry. */
  actions?: readonly ToastAction[];
  /** Stays until closed: no life bar. */
  sticky?: boolean;
  /** Life in ms, instead of the severity's. */
  life?: number;
  /** The ink style, for notices about the app itself. */
  contrast?: boolean;
}

export interface Toast extends Required<Pick<ToastOptions, "severity" | "summary">> {
  id: number;
  detail?: string;
  actions: readonly ToastAction[];
  contrast: boolean;
  /** 0: sticky. */
  life: number;
}

export const toastLife = { short: 5000, action: 10000, warning: 8000 } as const;

const toasts = shallowReactive<Toast[]>([]);
let counter = 0;

function lifeOf(options: ToastOptions): number {
  const severity = options.severity ?? "info";
  if (options.sticky || severity === "danger") return 0;
  if (options.life) return Math.max(options.life, toastLife.short);
  if (options.actions?.length) return toastLife.action;
  return severity === "warning" ? toastLife.warning : toastLife.short;
}

/** Show a toast; returns its id. */
export function showToast(options: ToastOptions): number {
  counter += 1;
  toasts.unshift({
    id: counter,
    severity: options.severity ?? "info",
    summary: options.summary,
    detail: options.detail,
    actions: (options.actions ?? []).slice(0, 2),
    contrast: options.contrast ?? false,
    life: lifeOf(options),
  });
  return counter;
}

export function dismissToast(id: number): void {
  const index = toasts.findIndex((toast) => toast.id === id);
  if (index !== -1) toasts.splice(index, 1);
}

export function clearToasts(): void {
  toasts.splice(0);
}

/** For ToastRegion: every toast, newest first. */
export function useToasts(): readonly Toast[] {
  return toasts;
}

export function useToast(): {
  show: typeof showToast;
  dismiss: typeof dismissToast;
  clear: typeof clearToasts;
} {
  return { show: showToast, dismiss: dismissToast, clear: clearToasts };
}
