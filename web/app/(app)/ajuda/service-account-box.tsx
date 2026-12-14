import { unstable_rethrow } from "next/navigation";

import { Skeleton } from "@/components/ui/skeleton";
import { apiFetch } from "@/lib/api";
import type { Settings } from "@/lib/types";

import { CopyButton } from "./copy-button";

/** Highlighted like the status badges: the color token at 14%. */
const BOX = "flex items-center gap-3 rounded-xl border border-primary/30 bg-primary/14 py-2.5 pr-2.5 pl-4";

/** The service account email (from the API's settings) with a copy button. */
export async function ServiceAccountBox() {
  let email: string;
  try {
    ({ service_account_email: email } = await apiFetch<Settings>("/settings"));
  } catch (error) {
    // Let Next handle its own signals (redirect to /login, prerender bail-out).
    unstable_rethrow(error);
    return (
      <p className="text-body-small text-destructive">
        Não foi possível carregar o email da conta. Peça ao administrador.
      </p>
    );
  }

  return (
    <div className={BOX}>
      <code className="min-w-0 flex-1 font-mono text-body break-all text-foreground">
        {email}
      </code>
      <CopyButton text={email} />
    </div>
  );
}

export function ServiceAccountBoxSkeleton() {
  return (
    <div className={BOX} aria-busy="true">
      <Skeleton className="h-4 flex-1" />
      <Skeleton className="h-8 w-24 rounded-full" />
    </div>
  );
}
