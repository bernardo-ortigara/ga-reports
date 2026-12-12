"use client";

import { CircleAlert, RefreshCw } from "lucide-react";
import { useEffect } from "react";

import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";

import { ClientsHeader, SCHEDULE_NOTE } from "./clients-header";
import { SearchInput } from "./search-input";

type ClientsErrorProps = {
  error: unknown;
  /** Fetches the page again (Next 16); reset() would only re-render it. */
  retry: () => void;
};

export default function ClientsError({ error, retry }: ClientsErrorProps) {
  useEffect(() => {
    console.error(error);
  }, [error]);

  return (
    <div className="flex flex-col gap-6">
      <ClientsHeader subtitle={SCHEDULE_NOTE} />
      <SearchInput />
      <Alert variant="destructive" className="flex items-center gap-3 px-4 py-3.5">
        <CircleAlert aria-hidden className="size-4 shrink-0" />
        <div className="flex min-w-0 flex-1 flex-col gap-0.5">
          <AlertTitle className="text-body font-medium">
            Não foi possível carregar os clientes
          </AlertTitle>
          <AlertDescription className="text-body-small text-muted-foreground">
            A API não respondeu. Verifique a conexão e tente de novo.
          </AlertDescription>
        </div>
        <Button variant="outline" size="sm" className="text-foreground" onClick={() => retry()}>
          <RefreshCw aria-hidden />
          Tentar de novo
        </Button>
      </Alert>
    </div>
  );
}
