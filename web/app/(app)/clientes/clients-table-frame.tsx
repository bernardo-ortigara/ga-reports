import { Table, TableHead, TableHeader, TableRow } from "@/components/ui/table";

/** Card around the table and its header row, shared by the page and loading.tsx. */
export function ClientsTableFrame({ children }: { children: React.ReactNode }) {
  return (
    <div className="overflow-hidden rounded-[14px] border border-border bg-card shadow-glass-surface backdrop-blur-lg backdrop-saturate-150">
      <Table className="table-fixed text-body">
        <TableHeader>
          <TableRow className="hover:bg-transparent">
            <TableHead className="px-4 text-muted-foreground">Nome</TableHead>
            <TableHead className="w-[180px] px-4 text-muted-foreground">Situação</TableHead>
            <TableHead className="w-[240px] px-4 text-muted-foreground">Último envio</TableHead>
            <TableHead className="w-[160px] px-4 text-muted-foreground">Destinatários</TableHead>
          </TableRow>
        </TableHeader>
        {children}
      </Table>
    </div>
  );
}
