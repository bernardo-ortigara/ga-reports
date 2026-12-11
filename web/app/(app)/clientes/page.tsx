import { Suspense } from "react";

import { apiFetch } from "@/lib/api";
import type { Client } from "@/lib/types";

export default function ClientsPage() {
  return (
    <>
      <h1 className="text-title-page">Clientes</h1>
      <Suspense fallback={<p>Carregando...</p>}>
        <ClientList />
      </Suspense>
    </>
  )
}

async function ClientList() {
  const clients = await apiFetch<Client[]>("/clients");

  return (
    <ul>
      {clients.map((client) => (
        <li key={client.id}>
          {client.name} · {client.active ? "Ativo" : "Inativo"}
        </li>
      ))}
    </ul>
  );
}
