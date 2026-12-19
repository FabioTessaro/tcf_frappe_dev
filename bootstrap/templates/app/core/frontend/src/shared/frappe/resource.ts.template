// Reactive helpers for documents and lists (guide 104), on top of `call`.
//
//   const order = useResource<Order>("app.orders.api.get_order", () => ({ name: id.value }));
//   const orders = useList<OrderRow>("app.orders.api.list_orders", { rows: 50 });
//   orders.sort.value = [{ field: "date", order: "desc" }]; // reloads page 1
//
// Each keeps its loading and error state; a newer request supersedes an older
// one, whose answer is dropped. Lists send the sdk list query (BE-API-034) and
// read the list envelope (BE-API-031); `loadMore` appends the next page (phones).
import {
  computed,
  onScopeDispose,
  ref,
  shallowRef,
  toValue,
  watch,
  type ComputedRef,
  type MaybeRefOrGetter,
  type Ref,
  type ShallowRef,
} from "vue";

import { call } from "./call";
import type { AppError, ListFilter, ListPage, ListQuery, ListSort, NetworkError } from "./types";

export type ResourceError = AppError | NetworkError;
type Params = Record<string, unknown> | undefined;

export interface ResourceOptions<T> {
  /** Load at once and again when the params change (default true). */
  immediate?: boolean;
  /** The value before the first answer. */
  initial?: T;
}

export interface Resource<T> {
  data: ShallowRef<T | undefined>;
  error: ShallowRef<ResourceError | undefined>;
  loading: Ref<boolean>;
  /** Load again with the current params; resolves when the answer is in. */
  reload: () => Promise<void>;
}

/** Track one request: the latest one wins, an older answer is dropped. */
function latest() {
  let controller: AbortController | undefined;
  onScopeDispose(() => controller?.abort());
  return {
    start(): AbortController {
      controller?.abort();
      controller = new AbortController();
      return controller;
    },
    isCurrent(c: AbortController): boolean {
      return c === controller && !c.signal.aborted;
    },
  };
}

/** A document (or any read) from the whitelisted METHOD, called with PARAMS. */
export function useResource<T>(
  method: string,
  params?: MaybeRefOrGetter<Params>,
  options: ResourceOptions<T> = {},
): Resource<T> {
  const data = shallowRef<T | undefined>(options.initial);
  const error = shallowRef<ResourceError | undefined>();
  const loading = ref(false);
  const tracker = latest();

  async function reload(): Promise<void> {
    const controller = tracker.start();
    loading.value = true;
    error.value = undefined;
    try {
      const value = await call<T>(method, toValue(params), { signal: controller.signal });
      if (tracker.isCurrent(controller)) data.value = value;
    } catch (cause) {
      if (tracker.isCurrent(controller)) error.value = cause as ResourceError;
    } finally {
      if (tracker.isCurrent(controller)) loading.value = false;
    }
  }

  if (options.immediate !== false)
    watch(() => toValue(params), reload, { immediate: true, deep: true });
  return { data, error, loading, reload };
}

export interface ListOptions {
  /** Rows per page (default 20; the endpoint caps it). */
  rows?: number;
  sort?: ListSort[];
  filters?: Record<string, ListFilter>;
  /** The endpoint's other parameters, sent with the list query. */
  params?: MaybeRefOrGetter<Params>;
  /** Load page 1 at once, and again when sort, filters or params change (default true). */
  immediate?: boolean;
}

export interface ListResource<T> {
  items: ShallowRef<T[]>;
  total: Ref<number>;
  page: Ref<number>;
  rows: Ref<number>;
  sort: Ref<ListSort[]>;
  filters: Ref<Record<string, ListFilter>>;
  loading: Ref<boolean>;
  error: ShallowRef<ResourceError | undefined>;
  /** Whether rows remain after the ones loaded. */
  hasMore: ComputedRef<boolean>;
  /** Load PAGE (default: the current one), replacing the items. */
  load: (page?: number) => Promise<void>;
  /** Append the next page ("load more" on phones). */
  loadMore: () => Promise<void>;
  /** Load page 1 again. */
  reload: () => Promise<void>;
}

/** A list from the whitelisted list endpoint METHOD (BE-API-034). */
export function useList<T>(method: string, options: ListOptions = {}): ListResource<T> {
  const items = shallowRef<T[]>([]);
  const total = ref(0);
  const page = ref(1);
  const rows = ref(options.rows ?? 20);
  const sort = ref<ListSort[]>(options.sort ?? []);
  const filters = ref<Record<string, ListFilter>>(options.filters ?? {});
  const loading = ref(false);
  const error = shallowRef<ResourceError | undefined>();
  const tracker = latest();
  // The first page the items hold: later pages are appended after it (loadMore).
  const first = ref(1);

  function query(wanted: number): ListQuery & Record<string, unknown> {
    return {
      ...toValue(options.params),
      page: wanted,
      rows: rows.value,
      sort: sort.value,
      filters: filters.value,
    };
  }

  async function fetchPage(wanted: number, append: boolean): Promise<void> {
    const controller = tracker.start();
    loading.value = true;
    error.value = undefined;
    try {
      const result = await call<ListPage<T>>(method, query(wanted), {
        signal: controller.signal,
      });
      if (!tracker.isCurrent(controller)) return;
      items.value = append ? [...items.value, ...result.items] : result.items;
      total.value = result.total;
      page.value = result.page;
      if (!append) first.value = result.page;
    } catch (cause) {
      if (tracker.isCurrent(controller)) error.value = cause as ResourceError;
    } finally {
      if (tracker.isCurrent(controller)) loading.value = false;
    }
  }

  const hasMore = computed(() => (first.value - 1) * rows.value + items.value.length < total.value);
  const load = (wanted = page.value) => fetchPage(wanted, false);
  const loadMore = () => (hasMore.value ? fetchPage(page.value + 1, true) : Promise.resolve());
  const reload = () => fetchPage(1, false);

  if (options.immediate !== false)
    watch(
      () => [sort.value, filters.value, rows.value, toValue(options.params)],
      () => void reload(),
      { immediate: true, deep: true },
    );
  return {
    items,
    total,
    page,
    rows,
    sort,
    filters,
    loading,
    error,
    hasMore,
    load,
    loadMore,
    reload,
  };
}
