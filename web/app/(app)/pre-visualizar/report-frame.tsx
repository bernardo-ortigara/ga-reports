import { CircleAlert } from "lucide-react";

import { Skeleton } from "@/components/ui/skeleton";
import { ApiError, apiFetchText } from "@/lib/api";
import { formatLongPeriod } from "@/lib/format";

type ReportFrameProps = {
  clientId: number;
  clientName: string;
  period: string;
};

/**
 * The report email exactly as the client receives it. `sandbox=""`: no
 * scripts, no forms, its own origin; its styles stay inside the iframe.
 */
export async function ReportFrame({ clientId, clientName, period }: ReportFrameProps) {
  let html: string;
  try {
    html = await apiFetchText(`/clients/${clientId}/preview?period=${period}`);
  } catch (error) {
    if (error instanceof ApiError) {
      return <ReportError detail={typeof error.detail === "string" ? error.detail : null} />;
    }
    throw error;
  }

  return (
    <iframe
      srcDoc={html}
      sandbox=""
      referrerPolicy="no-referrer"
      title={`Relatório de ${formatLongPeriod(period)} para ${clientName}`}
      className="block size-full border-0"
    />
  );
}

/** Shown on the canvas while the report loads: the email's 600px column. */
export function ReportFrameSkeleton() {
  return (
    <div className="flex h-full justify-center overflow-hidden px-4 pt-4" aria-busy="true">
      <div className="flex w-[600px] max-w-full flex-col gap-3">
        <Skeleton className="h-[176px] rounded-[20px] bg-[#e4ddd6]" />
        {[0, 1, 2].map((row) => (
          <div key={row} className="flex gap-3">
            <Skeleton className="h-[106px] flex-1 rounded-[20px] bg-[#e4ddd6]" />
            <Skeleton className="h-[106px] flex-1 rounded-[20px] bg-[#e4ddd6]" />
          </div>
        ))}
      </div>
    </div>
  );
}

/** The API could not build the report (GA error, for example). The selects still work. */
function ReportError({ detail }: { detail: string | null }) {
  return (
    <div className="flex h-full items-center justify-center px-4">
      <div
        role="alert"
        className="flex w-[480px] max-w-full items-start gap-3 rounded-[14px] bg-white px-4 py-3.5 text-[#22201e]"
      >
        <CircleAlert aria-hidden className="mt-0.5 size-4 shrink-0 text-[#b3122b]" />
        <div className="flex min-w-0 flex-col gap-0.5">
          <p className="text-body font-medium">Não foi possível gerar o relatório</p>
          <p className="text-body-small break-words text-[#5f5b56]">
            {detail ?? "A API não respondeu. Verifique a conexão e tente de novo."}
          </p>
        </div>
      </div>
    </div>
  );
}
