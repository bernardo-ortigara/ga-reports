"use client";

import { useRouter } from "next/navigation";
import { useId } from "react";

import { RUN_STATUS_LABELS } from "@/components/run-status-badge";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { formatLongPeriod } from "@/lib/format";
import { cn } from "@/lib/utils";

import { RUN_STATUSES, historyHref, type HistoryFilters as Filters } from "./filters";

/** Radix Select items cannot have an empty value. */
const ALL = "all";

type Option = { value: string; label: string };

type HistoryFiltersProps = {
  filters?: Filters;
  clients?: { id: number; name: string }[];
  periods?: string[];
  /** Loading: muted text. Error: normal text. Both cannot be opened. */
  state?: "ready" | "loading" | "error";
};

/** Filters "Cliente", "Mês" and "Status" (frame "Histórico"). Each change goes back to page 1. */
export function HistoryFilters({
  filters = { page: 1 },
  clients = [],
  periods = [],
  state = "ready",
}: HistoryFiltersProps) {
  const router = useRouter();
  const disabled = state !== "ready";

  // A month typed in the URL without runs still shows as selected.
  const periodOptions =
    filters.period && !periods.includes(filters.period) ? [filters.period, ...periods] : periods;

  function change(next: Partial<Filters>) {
    router.push(historyHref({ ...filters, ...next, page: 1 }));
  }

  return (
    <div className="flex items-end gap-3">
      <FilterSelect
        label="Cliente"
        width="w-[240px]"
        allLabel="Todos os clientes"
        value={filters.client === undefined ? undefined : String(filters.client)}
        options={clients.map((client) => ({ value: String(client.id), label: client.name }))}
        onChange={(value) => change({ client: value === undefined ? undefined : Number(value) })}
        disabled={disabled}
        muted={state === "loading"}
      />
      <FilterSelect
        label="Mês"
        width="w-[200px]"
        allLabel="Todos os meses"
        value={filters.period}
        options={periodOptions.map((period) => ({ value: period, label: formatLongPeriod(period) }))}
        onChange={(period) => change({ period })}
        disabled={disabled}
        muted={state === "loading"}
      />
      <FilterSelect
        label="Status"
        width="w-[180px]"
        allLabel="Todos os status"
        value={filters.status}
        options={RUN_STATUSES.map((status) => ({ value: status, label: RUN_STATUS_LABELS[status] }))}
        onChange={(value) => change({ status: RUN_STATUSES.find((s) => s === value) })}
        disabled={disabled}
        muted={state === "loading"}
      />
    </div>
  );
}

type FilterSelectProps = {
  label: string;
  width: string;
  allLabel: string;
  value: string | undefined;
  options: Option[];
  onChange: (value: string | undefined) => void;
  disabled: boolean;
  muted: boolean;
};

function FilterSelect({
  label,
  width,
  allLabel,
  value,
  options,
  onChange,
  disabled,
  muted,
}: FilterSelectProps) {
  const id = useId();
  // Shown by us, not by Radix, so the server render already has the text.
  const selectedLabel = options.find((option) => option.value === value)?.label ?? allLabel;

  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="text-caption font-medium text-muted-foreground">
        {label}
      </label>
      <Select
        value={value ?? ALL}
        onValueChange={(next) => onChange(next === ALL ? undefined : next)}
        disabled={disabled}
      >
        <SelectTrigger
          id={id}
          className={cn(
            "h-9 rounded-[10px] border-0 bg-input pr-2.5 pl-3 text-body text-foreground disabled:cursor-default disabled:opacity-100 data-[size=default]:h-9 dark:bg-input dark:hover:bg-input/80 [&_svg]:text-foreground *:data-[slot=select-value]:block *:data-[slot=select-value]:truncate",
            muted && "text-muted-foreground [&_svg]:text-muted-foreground",
            width,
          )}
        >
          <SelectValue>{selectedLabel}</SelectValue>
        </SelectTrigger>
        <SelectContent position="popper" align="start">
          <SelectItem value={ALL}>{allLabel}</SelectItem>
          {options.map((option) => (
            <SelectItem key={option.value} value={option.value}>
              {option.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  );
}
