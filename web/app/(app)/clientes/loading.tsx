import { Skeleton } from "@/components/ui/skeleton";
import { TableBody, TableCell, TableRow } from "@/components/ui/table";

import { ClientsHeader, SCHEDULE_NOTE } from "./clients-header";
import { ClientsTableFrame } from "./clients-table-frame";
import { SearchInput } from "./search-input";

/** Name column widths from the frame "Clientes / Carregando". */
const NAME_WIDTHS = ["w-[180px]", "w-[140px]", "w-[200px]", "w-[120px]", "w-[160px]"];

export default function ClientsLoading() {
  return (
    <div className="flex flex-col gap-6" aria-busy="true">
      <ClientsHeader subtitle={SCHEDULE_NOTE} />
      <SearchInput disabled />
      <ClientsTableFrame>
        <TableBody>
          {NAME_WIDTHS.map((nameWidth) => (
            <TableRow key={nameWidth} className="hover:bg-transparent">
              <TableCell className="h-[52px] px-4">
                <Skeleton className={`h-3 ${nameWidth}`} />
              </TableCell>
              <TableCell className="px-4">
                <Skeleton className="h-3 w-14" />
              </TableCell>
              <TableCell className="px-4">
                <Skeleton className="h-3 w-[120px]" />
              </TableCell>
              <TableCell className="px-4">
                <Skeleton className="h-3 w-6" />
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </ClientsTableFrame>
    </div>
  );
}
