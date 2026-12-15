import { FileText } from "lucide-react";

import { RunStatusBadge } from "@/components/run-status-badge";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { formatDateTime, formatPeriod } from "@/lib/format";
import type { Run } from "@/lib/types";

/** Card around the table and its header row (frame "Histórico"). */
function HistoryTableFrame({ children }: { children: React.ReactNode }) {
  return (
    <div className="overflow-hidden rounded-[14px] border border-border bg-card shadow-glass-surface backdrop-blur-lg backdrop-saturate-150">
      <Table className="table-fixed text-body">
        <TableHeader>
          <TableRow className="hover:bg-transparent">
            <TableHead className="h-10 w-[130px] px-4 text-muted-foreground">Mês</TableHead>
            <TableHead className="h-10 px-4 text-muted-foreground">Cliente</TableHead>
            <TableHead className="h-10 w-[130px] px-4 text-muted-foreground">Status</TableHead>
            <TableHead className="h-10 w-[180px] px-4 text-muted-foreground">Enviado em</TableHead>
            <TableHead className="h-10 w-[340px] px-4 text-muted-foreground">Erro</TableHead>
            <TableHead className="h-10 w-[140px] px-4">
              <span className="sr-only">PDF</span>
            </TableHead>
          </TableRow>
        </TableHeader>
        {children}
      </Table>
    </div>
  );
}

export function HistoryTable({ runs }: { runs: Run[] }) {
  return (
    <HistoryTableFrame>
      <TableBody>
        {runs.map((run) => (
          <RunRow key={run.id} run={run} />
        ))}
      </TableBody>
    </HistoryTableFrame>
  );
}

function RunRow({ run }: { run: Run }) {
  const period = formatPeriod(run.period);
  return (
    <TableRow className="hover:bg-transparent">
      <TableCell className="h-[52px] px-4 text-foreground">{period}</TableCell>
      <TableCell className="truncate px-4 text-foreground">{run.client_name}</TableCell>
      <TableCell className="px-4">
        <RunStatusBadge status={run.status} />
      </TableCell>
      <TableCell className="px-4 text-muted-foreground">
        {run.sent_at ? formatDateTime(run.sent_at) : "—"}
      </TableCell>
      <TableCell className="px-4 text-muted-foreground">
        {run.error && (
          // One line here; the whole stored text on hover.
          <span title={run.error} className="block truncate">
            {run.error}
          </span>
        )}
      </TableCell>
      <TableCell className="px-4 text-right">
        {run.has_pdf && (
          <Button variant="ghost" size="sm" className="text-foreground" asChild>
            {/* A route handler, not a page: it redirects to the signed URL. */}
            <a
              href={`/historico/${run.id}/pdf`}
              target="_blank"
              rel="noopener noreferrer"
              aria-label={`Abrir PDF de ${run.client_name}, ${period}`}
            >
              <FileText aria-hidden />
              Abrir PDF
            </a>
          </Button>
        )}
      </TableCell>
    </TableRow>
  );
}

/** Client column widths from the frame "Histórico / Carregando". */
const CLIENT_WIDTHS = [
  "w-[150px]",
  "w-[120px]",
  "w-[170px]",
  "w-[110px]",
  "w-[150px]",
  "w-[130px]",
  "w-[160px]",
  "w-[120px]",
];

export function HistoryTableSkeleton() {
  return (
    <HistoryTableFrame>
      <TableBody>
        {CLIENT_WIDTHS.map((clientWidth, index) => (
          <TableRow key={index} className="hover:bg-transparent">
            <TableCell className="h-[52px] px-4">
              <Skeleton className="h-3 w-16" />
            </TableCell>
            <TableCell className="px-4">
              <Skeleton className={`h-3 ${clientWidth}`} />
            </TableCell>
            <TableCell className="px-4">
              <Skeleton className="h-3 w-16" />
            </TableCell>
            <TableCell className="px-4">
              <Skeleton className="h-3 w-[120px]" />
            </TableCell>
            <TableCell className="px-4" />
            <TableCell className="px-4">
              <Skeleton className="ml-auto h-3 w-[72px]" />
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </HistoryTableFrame>
  );
}
