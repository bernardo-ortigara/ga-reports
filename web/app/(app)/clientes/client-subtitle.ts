import { formatLongDate } from "@/lib/format";
import type { Client, LastRun } from "@/lib/types";

function lastRunNote(run: LastRun | null): string {
  if (!run) {
    return "nenhum envio ainda";
  }
  switch (run.status) {
    case "sent":
      return `último envio em ${formatLongDate(run.sent_at ?? run.attempted_at)}`;
    case "failed":
      return `último envio falhou em ${formatLongDate(run.attempted_at)}`;
    case "pending":
      return "envio em andamento";
  }
}

/** "Ativo · último envio em 5 de novembro de 2026" */
export function clientSubtitle(client: Client): string {
  return `${client.active ? "Ativo" : "Inativo"} · ${lastRunNote(client.last_run)}`;
}
