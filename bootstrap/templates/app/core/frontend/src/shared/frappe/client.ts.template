// The request layer (guide 104): the only place that calls fetch (FE-CLI-001).
// Every request carries the CSRF token and an X-Trace-Id (SYS-LIFE-001); every
// response's X-Build-Id is compared with this page's (CT-BOOT-004); failures
// arrive as AppError, parsed from the error envelope (CT-ERR-001). Reads are
// retried with backoff on a network failure or core.rate_limited, writes never
// (FE-CLI-005); a network failure marks the connection lost until a request,
// or the reconnect ping, gets a response again (FE-CACHE-005).
import { boot } from "./session";
import { AppError, NetworkError, type ErrorEnvelope } from "./types";

export const TRACE_HEADER = "X-Trace-Id";
export const BUILD_HEADER = "X-Build-Id";

export interface RequestOptions {
  method?: "GET" | "POST";
  /** GET: the query string; POST: the JSON body. */
  data?: Record<string, unknown>;
  /** POST only: a multipart body instead of DATA (file uploads, BE-FILE-005). */
  form?: FormData;
  /** The user action this request belongs to; a new trace otherwise. */
  traceId?: string;
  signal?: AbortSignal;
  /** Let the request finish after the page is closed (preferences saved on leaving). */
  keepalive?: boolean;
  /** GET only: retry on a network failure or core.rate_limited (default true, FE-CLI-005). */
  retry?: boolean;
}

/** Delays of the client, in ms; tests shorten them. */
export const timing = {
  /** Before each retry of a read; ±20 % jitter. */
  retries: [500, 1000, 2000],
  /** A core.rate_limited read is retried only when retry_after is at most this. */
  maxRetryAfter: 10_000,
  /** The reconnect ping while offline: the first delay, doubled up to the last. */
  pingFirst: 2000,
  pingMax: 30_000,
};

/** The method the reconnect ping calls: Frappe's, open to guests. */
export const PING_PATH = "/api/method/ping";

type Listener<T> = (value: T) => void;

const listeners = {
  build: new Set<Listener<string>>(),
  sessionExpired: new Set<Listener<AppError>>(),
  connection: new Set<Listener<boolean>>(),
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

/** Called with false when the connection is lost, with true when it returns (FE-CACHE-005). */
export function onConnectionChange(listener: Listener<boolean>): () => void {
  listeners.connection.add(listener);
  return () => listeners.connection.delete(listener);
}

let buildReported = false;
let online = true;
let pingTimer: ReturnType<typeof setTimeout> | undefined;
let pingDelay = 0;

/** Whether the last request got a response (true until one fails on the network). */
export function isOnline(): boolean {
  return online;
}

function setOnline(value: boolean): void {
  if (value === online) return;
  online = value;
  if (value) {
    clearTimeout(pingTimer);
    pingTimer = undefined;
    window.removeEventListener("online", checkConnection);
  } else {
    pingDelay = timing.pingFirst;
    schedulePing();
    // The browser's own signal: check at once, not at the next ping.
    window.addEventListener("online", checkConnection);
  }
  for (const listener of listeners.connection) listener(value);
}

function schedulePing(): void {
  clearTimeout(pingTimer);
  pingTimer = setTimeout(() => {
    pingDelay = Math.min(pingDelay * 2, timing.pingMax);
    void checkConnection();
  }, pingDelay);
}

/**
 * Ping the server now ("Try now" of the ConnectionBanner, the browser's online
 * event): any response means the connection is back; a failure waits for the
 * next ping.
 */
export async function checkConnection(): Promise<boolean> {
  if (online) return true;
  try {
    await fetch(PING_PATH, { headers: { Accept: "application/json" }, cache: "no-store" });
    setOnline(true);
  } catch {
    if (!online) schedulePing();
  }
  return online;
}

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
  // One trace for the action, retries included.
  const traceId = options.traceId ?? newTraceId();
  // Writes are never retried: the server may have applied one that failed on the way back.
  const retries = method === "GET" && options.retry !== false ? timing.retries : [];
  for (let attempt = 0; ; attempt++) {
    try {
      return await send<T>(path, method, traceId, options);
    } catch (error) {
      const delay = retryDelay(error, retries.at(attempt));
      if (delay === undefined || options.signal?.aborted) throw error;
      await wait(delay, options.signal);
    }
  }
}

/** How long to wait before retrying after ERROR, or undefined not to retry (FE-CLI-005). */
function retryDelay(error: unknown, base: number | undefined): number | undefined {
  if (base === undefined) return undefined;
  if (error instanceof NetworkError) return base * (0.8 + Math.random() * 0.4);
  if (error instanceof AppError && error.code === "core.rate_limited") {
    const after = Number(error.params.retry_after) * 1000;
    if (!Number.isFinite(after)) return base;
    return after <= timing.maxRetryAfter ? Math.max(after, base) : undefined;
  }
  return undefined;
}

function wait(ms: number, signal?: AbortSignal): Promise<void> {
  return new Promise((resolve, reject) => {
    const timer = setTimeout(resolve, ms);
    signal?.addEventListener("abort", () => {
      clearTimeout(timer);
      reject(signal.reason as Error);
    });
  });
}

async function send<T>(
  path: string,
  method: "GET" | "POST",
  traceId: string,
  options: RequestOptions,
): Promise<T> {
  const headers: Record<string, string> = { Accept: "application/json", [TRACE_HEADER]: traceId };
  if (boot.csrf_token) headers["X-Frappe-CSRF-Token"] = boot.csrf_token;
  let url = path;
  let body: string | FormData | undefined;
  if (method === "POST" && options.form) {
    // The browser sets the multipart Content-Type with its boundary.
    body = options.form;
  } else if (method === "GET" && options.data) {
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
    setOnline(false);
    throw new NetworkError(traceId, cause);
  }
  setOnline(true);
  checkBuild(response);
  if (!response.ok) throw await failure(response, traceId);
  return (await response.json()) as T;
}

/**
 * PUT BODY to URL, a link the server signed for the object store (one part of a large
 * upload, guide 208). It goes to another origin: no cookies, CSRF token or trace header.
 * Resolves with the part's ETag; rejects with NetworkError, or AppError("core.files.transfer_incomplete")
 * when the store refuses the part (an expired link: sign it again).
 */
export async function putToStore(url: string, body: Blob, signal?: AbortSignal): Promise<string> {
  const traceId = newTraceId();
  let response: Response;
  try {
    response = await fetch(url, { method: "PUT", body, credentials: "omit", signal });
  } catch (cause) {
    if (cause instanceof DOMException && cause.name === "AbortError") throw cause;
    throw new NetworkError(traceId, cause);
  }
  if (!response.ok)
    throw new AppError(
      {
        code: "core.files.transfer_incomplete",
        params: { status: response.status },
        message: "",
        fields: [],
        trace_id: traceId,
      },
      response.status,
    );
  return response.headers.get("ETag") ?? "";
}

/** For tests: forget the reported build change and the lost connection. */
export function resetClient(): void {
  buildReported = false;
  online = true;
  clearTimeout(pingTimer);
  pingTimer = undefined;
  window.removeEventListener("online", checkConnection);
}
