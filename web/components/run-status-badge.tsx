import { Badge } from "@/components/ui/badge";
import type { RunStatus } from "@/lib/types";

export const RUN_STATUS_LABELS: Record<RunStatus, string> = {
  sent: "Enviado",
  failed: "Falhou",
  pending: "Pendente",
};

const VARIANTS: Record<RunStatus, "success" | "failed" | "warning"> = {
  sent: "success",
  failed: "failed",
  pending: "warning",
};

/** Figma: "Badge" enviado / falhou (and pendente). */
export function RunStatusBadge({ status }: { status: RunStatus }) {
  return (
    <Badge variant={VARIANTS[status]} dot>
      {RUN_STATUS_LABELS[status]}
    </Badge>
  );
}
