import Link from "next/link";

import { Button } from "@/components/ui/button";

import { RUNS_PER_PAGE, historyHref, type HistoryFilters } from "./filters";

const PAGE_BUTTON = "text-foreground disabled:opacity-50";

/** "Mostrando 1–8 de 10 envios" */
export function showingNote(page: number, total: number): string {
  const from = (page - 1) * RUNS_PER_PAGE + 1;
  const to = Math.min(page * RUNS_PER_PAGE, total);
  return `Mostrando ${from}–${to} de ${total} ${total === 1 ? "envio" : "envios"}`;
}

type HistoryPaginationProps = {
  filters: HistoryFilters;
  total: number;
};

/** Frame "Histórico": count on the left, "Anterior · Página P de T · Próxima" on the right. */
export function HistoryPagination({ filters, total }: HistoryPaginationProps) {
  const pages = Math.max(1, Math.ceil(total / RUNS_PER_PAGE));
  const { page } = filters;

  return (
    <PaginationBar note={showingNote(page, total)}>
      <PageLink filters={filters} page={page - 1} enabled={page > 1}>
        Anterior
      </PageLink>
      <span className="text-body-small whitespace-nowrap text-muted-foreground">
        Página {page} de {pages}
      </span>
      <PageLink filters={filters} page={page + 1} enabled={page < pages}>
        Próxima
      </PageLink>
    </PaginationBar>
  );
}

/** Frame "Histórico / Carregando": the total is not known yet. */
export function HistoryPaginationSkeleton() {
  return (
    <PaginationBar note="Carregando envios…">
      <Button variant="outline" size="sm" className={PAGE_BUTTON} disabled>
        Anterior
      </Button>
      <Button variant="outline" size="sm" className={PAGE_BUTTON} disabled>
        Próxima
      </Button>
    </PaginationBar>
  );
}

function PaginationBar({ note, children }: { note: string; children: React.ReactNode }) {
  return (
    <nav aria-label="Paginação" className="flex items-center gap-3">
      <p className="flex-1 text-body-small text-muted-foreground">{note}</p>
      {children}
    </nav>
  );
}

function PageLink({
  filters,
  page,
  enabled,
  children,
}: {
  filters: HistoryFilters;
  page: number;
  enabled: boolean;
  children: React.ReactNode;
}) {
  if (!enabled) {
    return (
      <Button variant="outline" size="sm" className={PAGE_BUTTON} disabled>
        {children}
      </Button>
    );
  }
  return (
    <Button variant="outline" size="sm" className={PAGE_BUTTON} asChild>
      <Link href={historyHref({ ...filters, page })}>{children}</Link>
    </Button>
  );
}
