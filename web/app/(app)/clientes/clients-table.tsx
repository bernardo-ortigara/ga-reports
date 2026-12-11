"use client";

import { useState } from "react";

import { Badge } from "@/components/ui/badge";
import { TableBody, TableCell, TableRow } from "@/components/ui/table";
import { formatPeriod, matchesName } from "@/lib/format";
import type { Client, LastRun, RunStatus } from "@/lib/types";

import { ClientsTableFrame } from "./clients-table-frame";
import { SearchInput } from "./search-input";

const RUN_BADGES: Record<RunStatus, { label: string; variant: "success" | "failed" | "warning" }> = {
  sent: { label: "Enviado", variant: "success" },
  failed: { label: "Falhou", variant: "failed" },
  pending: { label: "Pendente", variant: "warning" },
};

/**
 * Search and table. The data comes from the server page; only the
 * filtering by name runs in the browser.
 */
export function ClientsTable({ clients }: { clients: Client[] }) {
  const [query, setQuery] = useState("");
  const visible = clients.filter((client) => matchesName(client.name, query));

  return (
    <>
      <SearchInput value={query} onChange={(event) => setQuery(event.target.value)} />
      <ClientsTableFrame>
        <TableBody>
          {visible.length === 0 ? (
            <TableRow className="hover:bg-transparent">
              <TableCell colSpan={4} className="h-[52px] px-4 text-center text-muted-foreground">
                Nenhum cliente encontrado
              </TableCell>
            </TableRow>
          ) : (
            visible.map((client) => <ClientRow key={client.id} client={client} />)
          )}
        </TableBody>
      </ClientsTableFrame>
    </>
  );
}

function ClientRow({ client }: { client: Client }) {
  return (
    <TableRow className="hover:bg-muted">
      <TableCell className="h-[52px] truncate px-4 text-foreground">{client.name}</TableCell>
      <TableCell className="px-4">
        {client.active ? (
          <Badge variant="outline" dot className="before:bg-success">
            Ativo
          </Badge>
        ) : (
          <Badge variant="muted" dot>
            Inativo
          </Badge>
        )}
      </TableCell>
      <TableCell className="px-4">
        <LastRunCell run={client.last_run} />
      </TableCell>
      <TableCell className="px-4 text-muted-foreground">{client.recipients.length}</TableCell>
    </TableRow>
  );
}

function LastRunCell({ run }: { run: LastRun | null }) {
  if (!run) {
    return <span className="text-muted-foreground">—</span>;
  }
  const badge = RUN_BADGES[run.status];
  return (
    <span className="flex items-center gap-2">
      <span className="text-foreground">{formatPeriod(run.period)}</span>
      <Badge variant={badge.variant} dot>
        {badge.label}
      </Badge>
    </span>
  );
}
