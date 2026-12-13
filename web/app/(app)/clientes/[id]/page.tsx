import { Eye } from "lucide-react";
import Link from "next/link";
import { notFound } from "next/navigation";

import { Button } from "@/components/ui/button";
import { ApiError, apiFetch } from "@/lib/api";
import type { Client } from "@/lib/types";

import { updateClientAction } from "../actions";
import { ClientForm } from "../client-form";
import { ClientPageHeader } from "../client-page-header";
import { clientSubtitle } from "../client-subtitle";
import { ClientActiveSection } from "./client-active-section";

async function getClient(id: string): Promise<Client> {
  if (!/^[1-9]\d*$/.test(id)) {
    notFound();
  }
  try {
    return await apiFetch<Client>(`/clients/${id}`);
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) {
      notFound();
    }
    throw error;
  }
}

/** Figma: "Cliente". */
export default async function ClientPage({ params }: PageProps<"/clientes/[id]">) {
  const { id } = await params;
  const client = await getClient(id);

  return (
    <div className="flex flex-col gap-6">
      <ClientPageHeader
        title={client.name}
        subtitle={clientSubtitle(client)}
        action={
          <Button variant="outline" className="text-foreground" asChild>
            <Link href={`/pre-visualizar?client=${client.id}`}>
              <Eye aria-hidden />
              Pré-visualizar relatório
            </Link>
          </Button>
        }
      />
      <ClientForm client={client} action={updateClientAction.bind(null, client.id)} />
      <ClientActiveSection clientId={client.id} name={client.name} active={client.active} />
    </div>
  );
}
