// The request layer (guide 104): the only place that calls fetch (FE-CLI-001).
// Every request carries the CSRF token and an X-Trace-Id (SYS-LIFE-001); every
// response's X-Build-Id is compared with this page's (CT-BOOT-004); failures
// arrive as AppError, parsed from the error envelope (CT-ERR-001).
import { boot } from "./session";
import { AppError, NetworkError, type ErrorEnvelope } from "./types";

export const TRACE_HEADER = "X-Trace-Id";
export const BUILD_HEADER = "X-Build-Id";

export interface RequestOptions {
  method?: "GET" | "POST";
  /** GET: the query string; POST: the JSON body. */
  data?: Record<string, unknown>;
  /** The user action this request belongs to; a new trace otherwise. */
  traceId?: string;
  signal?: AbortSignal;
  /** Let the request finish after the page is closed (preferences saved on leaving). */
  keepalive?: boolean;
}

type Listener<T> = (value: T) => void;

const listeners = {
  build: new Set<Listener<string>>(),
  sessionExpired: new Set<Listener<AppError>>(),
};

/** Called once, the first time a response comes from another build (CT-BOOT-004). */
export function onBuildChange(listener: Listener<string>): () => void {
  listeners.build.add(listener);
  return () => listeners.build.delete(listener);
}

/** Called when a response says the session has ended (`core.session_expired`). */
export function onSessionExpired(listener: Listener<AppError>): () => void {
  listeners.sessionExpired.add(listener);
  return () => listeners.sessionExpired.delete(listener);
}

let buildReported = false;

/** A random UUID v4 for X-Trace-Id. */
export function newTraceId(): string {
  // randomUUID needs a secure context (HTTPS or localhost): a development bench
  // served on http://<site>.local has only getRandomValues.
  if (typeof crypto.randomUUID === "function") return crypto.randomUUID();
  const bytes = crypto.getRandomValues(new Uint8Array(16));
  bytes.set([((bytes.at(6) ?? 0) & 0x0f) | 0x40], 6);
  bytes.set([((bytes.at(8) ?? 0) & 0x3f) | 0x80], 8);
  const hex = Array.from(bytes, (byte) => byte.toString(16).padStart(2, "0")).join("");
  return [
    hex.slice(0, 8),
    hex.slice(8, 12),
    hex.slice(12, 16),
    hex.slice(16, 20),
    hex.slice(20),
  ].join("-");
}

function checkBuild(response: Response): void {
  const build = response.headers.get(BUILD_HEADER);
  if (!build || !boot.build_id || build === boot.build_id || buildReported) return;
  buildReported = true;
  for (const listener of listeners.build) listener(build);
}

function isEnvelope(body: unknown): body is ErrorEnvelope {
  if (typeof body !== "object" || body === null || !("error" in body)) return false;
  const error = (body as { error: unknown }).error;
  return typeof error === "object" && error !== null && "code" in error;
}

async function failure(response: Response, traceId: string): Promise<AppError> {
  let body: unknown;
  try {
    body = await response.json();
  } catch {
    body = undefined;
  }
  // Every platform error is an envelope; anything else (a proxy's page) is internal.
  const envelope: ErrorEnvelope["error"] = isEnvelope(body)
    ? body.error
    : { code: "core.internal", params: {}, message: "", fields: [], trace_id: traceId };
  const error = new AppError(envelope, response.status);
  if (error.code === "core.session_expired")
    for (const listener of listeners.sessionExpired) listener(error);
  return error;
}

/** Send one request to PATH; resolve with its JSON body or reject with AppError / NetworkError. */
export async function request<T = unknown>(path: string, options: RequestOptions = {}): Promise<T> {
  const method = options.method ?? "GET";
  const traceId = options.traceId ?? newTraceId();
  const headers: Record<string, string> = { Accept: "application/json", [TRACE_HEADER]: traceId };
  if (boot.csrf_token) headers["X-Frappe-CSRF-Token"] = boot.csrf_token;
  let url = path;
  let body: string | undefined;
  if (method === "GET" && options.data) {
    const query = new URLSearchParams();
    for (const [key, value] of Object.entries(options.data))
      if (value !== undefined)
        query.set(key, typeof value === "string" ? value : JSON.stringify(value));
    url = `${path}?${query.toString()}`;
  } else if (options.data) {
    headers["Content-Type"] = "application/json";
    body = JSON.stringify(options.data);
  }
  let response: Response;
  try {
    response = await fetch(url, {
      method,
      headers,
      body,
      credentials: "same-origin",
      signal: options.signal,
      keepalive: options.keepalive,
    });
  } catch (cause) {
    if (cause instanceof DOMException && cause.name === "AbortError") throw cause;
    throw new NetworkError(traceId, cause);
  }
  checkBuild(response);
  if (!response.ok) throw await failure(response, traceId);
  return (await response.json()) as T;
}

/** For tests: forget the reported build change. */
export function resetClient(): void {
  buildReported = false;
}
