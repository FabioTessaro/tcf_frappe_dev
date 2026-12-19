// The single entry for whitelisted methods (guide 104): `call("app.feature.api.fn", data)`.
// Reads use GET; writes (`write: true`) use POST and are never retried (FE-CLI-005).
import { request, type RequestOptions } from "./client";

export interface CallOptions extends Pick<RequestOptions, "traceId" | "signal" | "keepalive"> {
  write?: boolean;
}

export async function call<T = unknown>(
  method: string,
  data?: Record<string, unknown>,
  options: CallOptions = {},
): Promise<T> {
  const body = await request<{ message?: T }>(`/api/method/${method}`, {
    method: options.write ? "POST" : "GET",
    data,
    traceId: options.traceId,
    signal: options.signal,
    keepalive: options.keepalive,
  });
  return body.message as T;
}
