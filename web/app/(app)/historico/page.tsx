import { History } from "lucide-react";
import Link from "next/link";
import { Suspense } from "react";

import { EmptyState } from "@/components/empty-state";
import { Button } from "@/components/ui/button";
import { apiFetch } from "@/lib/api";
import type { Client, RunPage } from "@/lib/types";

import { hasFilters, parseFilters, runsApiPath, type HistoryFilters as Filters } from "./filters";
import { HistoryFilters } from "./history-filters";
import { HistoryHeader } from "./history-header";
import { HistoryPagination, HistoryPaginationSkeleton } from "./history-pagination";
import { HistoryTable, HistoryTableSkeleton } from "./history-table";

/**
 * The header is static. Reading searchParams waits inside a Suspense
 * (Cache Components), so the shell shows "Histórico / Carregando" at once.
 */
export default function HistoryPage({ searchParams }: PageProps<"/historico">) {
  return (
    <div className="flex flex-1 flex-col gap-6">
      <HistoryHeader />
      <Suspense
        fallback={
          <>
            <HistoryFilters state="loading" />
            <RunsSkeleton />
          </>
        }
      >
        <HistoryResults searchParams={searchParams} />
      </Suspense>
    </div>
  );
}

async function HistoryResults({ searchParams }: Pick<PageProps<"/historico">, "searchParams">) {
  const filters = parseFilters(await searchParams);
  const [clients, periods] = await Promise.all([
    apiFetch<Client[]>("/clients"),
    apiFetch<string[]>("/runs/periods"),
  ]);

  return (
    <>
      <HistoryFilters filters={filters} clients={clients} periods={periods} />
      {/* A new key per URL: each filter or page change shows the skeleton again. */}
      <Suspense key={runsApiPath(filters)} fallback={<RunsSkeleton />}>
        <Runs filters={filters} />
      </Suspense>
    </>
  );
}

async function Runs({ filters }: { filters: Filters }) {
  const { items, total } = await apiFetch<RunPage>(runsApiPath(filters));

  if (items.length === 0) {
    return <NoRuns filtered={hasFilters(filters) || total > 0} />;
  }
  return (
    <>
      <HistoryTable runs={items} />
      <HistoryPagination filters={filters} total={total} />
    </>
  );
}

function RunsSkeleton() {
  return (
    <div className="flex flex-col gap-6" aria-busy="true">
      <HistoryTableSkeleton />
      <HistoryPaginationSkeleton />
    </div>
  );
}

/** Frame "Histórico / Vazio". `filtered`: filters (or a page past the end) hide the runs. */
function NoRuns({ filtered }: { filtered: boolean }) {
  return (
    <div className="flex flex-1 items-center justify-center">
      {filtered ? (
        <EmptyState
          icon={History}
          title="Nenhum envio encontrado"
          description="Nenhum envio corresponde aos filtros escolhidos. Tente outro cliente, mês ou status."
          action={
            <Button variant="outline" size="sm" className="text-foreground" asChild>
              <Link href="/historico">Limpar filtros</Link>
            </Button>
          }
        />
      ) : (
        <EmptyState
          icon={History}
          title="Nenhum envio ainda"
          description="Os envios aparecem aqui depois do primeiro dia 5."
        />
      )}
    </div>
  );
}
