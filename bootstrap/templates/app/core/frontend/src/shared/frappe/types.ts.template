// Types of the Frappe client layer (guide 104).
export type { ErrorCode, ErrorParams } from "./generated/error-codes";

/** One invalid input field (FE-CLI-003). */
export interface FieldError {
  field: string;
  code: string;
  params: Record<string, unknown>;
}

/** The error envelope of guide 30. */
export interface ErrorEnvelope {
  error: {
    code: string;
    params: Record<string, unknown>;
    message: string;
    fields: FieldError[];
    trace_id: string;
  };
}

/**
 * A failed call, by catalog code (FE-CLI-002: handle errors by `code`, never by
 * `message`). `code` may be one this build does not know yet (CT-ERR-006).
 */
export class AppError extends Error {
  readonly code: string;
  readonly params: Record<string, unknown>;
  readonly fields: readonly FieldError[];
  readonly traceId: string;
  readonly status: number;

  constructor(envelope: ErrorEnvelope["error"], status: number) {
    super(envelope.message);
    this.name = "AppError";
    this.code = envelope.code;
    this.params = envelope.params;
    this.fields = envelope.fields;
    this.traceId = envelope.trace_id;
    this.status = status;
  }
}

/** The server could not be reached (FE-CACHE-005); `traceId` is the request's own. */
export class NetworkError extends Error {
  readonly traceId: string;

  constructor(traceId: string, cause?: unknown) {
    super("network failure", { cause });
    this.name = "NetworkError";
    this.traceId = traceId;
  }
}

/** An operator of the sdk list query (BE-API-034). */
export type ListOperator =
  | "contains"
  | "notContains"
  | "startsWith"
  | "endsWith"
  | "equals"
  | "notEquals"
  | "lt"
  | "gt"
  | "between"
  | "before"
  | "after"
  | "lastDays"
  | "empty"
  | "notEmpty";

/** One sort key of a list query, in priority order. */
export interface ListSort {
  field: string;
  order: "asc" | "desc";
}

/** One condition on a key: `between` uses `value` to `to`, inclusive. */
export interface ListCondition {
  operator: ListOperator;
  value?: unknown;
  to?: unknown;
}

/** The filter of one key: one of `values`, and/or `conditions` joined by `join`. */
export interface ListFilter {
  values?: unknown[];
  conditions?: ListCondition[];
  join?: "and" | "or";
}

/** The sdk list query every list endpoint accepts (BE-API-034). */
export interface ListQuery {
  page: number;
  rows: number;
  sort: ListSort[];
  filters: Record<string, ListFilter>;
}

/** The sdk list envelope (BE-API-031): one page and the total the query matches. */
export interface ListPage<T> {
  items: T[];
  total: number;
  page: number;
}

/** What the user may do with one document, as the server says (UX only, SEC-MOD-005). */
export type DocPermission =
  | "read"
  | "write"
  | "create"
  | "delete"
  | "submit"
  | "cancel"
  | "amend"
  | "print"
  | "email"
  | "share";
export type DocPermissions = Partial<Record<DocPermission, boolean>>;
