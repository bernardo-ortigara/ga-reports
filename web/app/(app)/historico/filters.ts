// The history filters live in the URL: /historico?client=…&period=…&status=…&page=…
// Pure helpers, safe on the server and in the browser.

import type { RunStatus } from "@/lib/types";

export const RUNS_PER_PAGE = 8;

export const RUN_STATUSES: RunStatus[] = ["sent", "failed", "pending"];

export type HistoryFilters = {
  client?: number;
  /** YYYY-MM */
  period?: string;
  status?: RunStatus;
  /** 1 or more. */
  page: number;
};

type SearchParams = Record<string, string | string[] | undefined>;

const ID = /^[1-9]\d*$/;
const PERIOD = /^\d{4}-(0[1-9]|1[0-2])$/;

function first(value: string | string[] | undefined): string | undefined {
  return Array.isArray(value) ? value[0] : value;
}

function positiveInt(value: string | undefined): number | undefined {
  if (!value || !ID.test(value)) {
    return undefined;
  }
  const number = Number(value);
  return Number.isSafeInteger(number) ? number : undefined;
}

/** Reads the filters from the URL. Values the API would refuse are dropped. */
export function parseFilters(searchParams: SearchParams): HistoryFilters {
  const period = first(searchParams.period);
  const status = first(searchParams.status);
  return {
    client: positiveInt(first(searchParams.client)),
    period: period && PERIOD.test(period) ? period : undefined,
    status: RUN_STATUSES.find((s) => s === status),
    page: positiveInt(first(searchParams.page)) ?? 1,
  };
}

export function hasFilters(filters: HistoryFilters): boolean {
  return filters.client !== undefined || filters.period !== undefined || filters.status !== undefined;
}

/** The page's URL for these filters; page 1 is left out. */
export function historyHref(filters: HistoryFilters): string {
  const params = new URLSearchParams();
  if (filters.client !== undefined) params.set("client", String(filters.client));
  if (filters.period) params.set("period", filters.period);
  if (filters.status) params.set("status", filters.status);
  if (filters.page > 1) params.set("page", String(filters.page));
  const query = params.toString();
  return query ? `/historico?${query}` : "/historico";
}

/** The GET /runs path for these filters. */
export function runsApiPath(filters: HistoryFilters): string {
  const params = new URLSearchParams({ page: String(filters.page) });
  if (filters.client !== undefined) params.set("client_id", String(filters.client));
  if (filters.period) params.set("period", filters.period);
  if (filters.status) params.set("status", filters.status);
  return `/runs?${params}`;
}
