import { EmptyState } from "@/components/empty-state";
import { apiFetch } from "@/lib/api";
import type { Client } from "@/lib/types";

import { ClientsHeader, NewClientButton, SCHEDULE_NOTE, clientCountNote } from "./clients-header";
import { ClientsTable } from "./clients-table";

export default async function ClientsPage() {
  const clients = await apiFetch<Client[]>("/clients");

  if (clients.length === 0) {
    return (
      <div className="flex flex-1 flex-col gap-6">
        <ClientsHeader subtitle={SCHEDULE_NOTE} showAction={false} />
        <div className="flex flex-1 items-center justify-center">
          <EmptyState
            title="Nenhum cliente cadastrado"
            description="Cadastre o primeiro cliente para que ele receba o relatório mensal por email."
            action={<NewClientButton />}
          />
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-6">
      <ClientsHeader subtitle={clientCountNote(clients.length)} />
      <ClientsTable clients={clients} />
    </div>
  );
}
