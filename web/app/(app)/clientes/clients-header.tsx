import { Plus } from "lucide-react";
import Link from "next/link";

import { Button } from "@/components/ui/button";

export const SCHEDULE_NOTE = "O relatório é enviado todo dia 5";

/** "4 clientes · o relatório é enviado todo dia 5" */
export function clientCountNote(count: number): string {
  const noun = count === 1 ? "cliente" : "clientes";
  return `${count} ${noun} · o relatório é enviado todo dia 5`;
}

export function NewClientButton() {
  return (
    <Button asChild>
      <Link href="/clientes/novo">
        <Plus aria-hidden />
        Novo cliente
      </Link>
    </Button>
  );
}

type ClientsHeaderProps = {
  subtitle: string;
  showAction?: boolean;
};

/** Page header (Figma: "Page header", frame "Clientes"). */
export function ClientsHeader({ subtitle, showAction = true }: ClientsHeaderProps) {
  return (
    <header className="flex items-end gap-4">
      <div className="flex min-w-0 flex-1 flex-col gap-1">
        <h1 className="text-title-page text-foreground">Clientes</h1>
        <p className="text-body-small text-muted-foreground">{subtitle}</p>
      </div>
      {showAction && <NewClientButton />}
    </header>
  );
}
