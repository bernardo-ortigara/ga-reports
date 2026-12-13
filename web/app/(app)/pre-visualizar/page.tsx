import { Users } from "lucide-react";
import Link from "next/link";
import { Suspense } from "react";

import { EmptyState } from "@/components/empty-state";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { apiFetch } from "@/lib/api";
import type { Client } from "@/lib/types";

import { choosePreview, previewPeriods, toPreviewClient } from "./preview";
import { PreviewHeader } from "./preview-header";
import { PreviewWorkspace } from "./preview-workspace";
import { ReportFrame, ReportFrameSkeleton } from "./report-frame";

/** Fills the window below the layout's padding (42px top, 40px bottom). */
const PAGE_HEIGHT = "h-[calc(100dvh-82px)] min-h-[560px]";

/**
 * Figma: "Pré-visualizar". The header is static. Reading searchParams waits
 * inside a Suspense (Cache Components), so the shell shows at once.
 */
export default function PreviewPage({ searchParams }: PageProps<"/pre-visualizar">) {
  return (
    <div className={`flex flex-col gap-5 ${PAGE_HEIGHT}`}>
      <PreviewHeader />
      <Suspense fallback={<PreviewSkeleton />}>
        <Preview searchParams={searchParams} />
      </Suspense>
    </div>
  );
}

async function Preview({ searchParams }: Pick<PageProps<"/pre-visualizar">, "searchParams">) {
  const params = await searchParams;
  const clients = await apiFetch<Client[]>("/clients");
  if (clients.length === 0) {
    return <NoClients />;
  }

  const periods = previewPeriods(new Date());
  const { client, period } = choosePreview(params, clients, periods);
  // A new key per client and month: the canvas shows the skeleton again and
  // the resend state starts over.
  const key = `${client.id}-${period}`;

  return (
    <PreviewWorkspace
      key={key}
      client={toPreviewClient(client)}
      clients={clients.map(({ id, name }) => ({ id, name }))}
      period={period}
      periods={periods}
    >
      <Suspense key={key} fallback={<ReportFrameSkeleton />}>
        <ReportFrame clientId={client.id} clientName={client.name} period={period} />
      </Suspense>
    </PreviewWorkspace>
  );
}

/** The canvas with the toolbar's outline, while the clients load. */
function PreviewSkeleton() {
  return (
    <div
      className="relative flex min-h-0 flex-1 flex-col overflow-hidden rounded-2xl bg-[#f1ece7]"
      aria-busy="true"
    >
      <div className="absolute top-4 left-1/2 flex -translate-x-1/2 items-center gap-1.5 rounded-full border border-glass-border bg-popover p-1.5 shadow-glass-control backdrop-blur-md backdrop-saturate-180">
        <Skeleton className="h-9 w-[230px] rounded-full bg-input" />
        <Skeleton className="h-9 w-[190px] rounded-full bg-input" />
        <Skeleton className="h-9 w-[118px] rounded-full bg-input" />
      </div>
      <div className="min-h-0 flex-1 pt-[76px]">
        <ReportFrameSkeleton />
      </div>
    </div>
  );
}

function NoClients() {
  return (
    <div className="flex flex-1 items-center justify-center">
      <EmptyState
        icon={Users}
        title="Nenhum cliente cadastrado"
        description="Cadastre um cliente para ver o relatório dele."
        action={
          <Button size="sm" asChild>
            <Link href="/clientes/novo">Novo cliente</Link>
          </Button>
        }
      />
    </div>
  );
}
