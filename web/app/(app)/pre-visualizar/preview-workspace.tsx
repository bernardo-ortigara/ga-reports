"use client";

import { CircleAlert, CircleCheck, FileText, RefreshCw, Send, X } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect, useId, useState, useTransition } from "react";

import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog";
import { Button } from "@/components/ui/button";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { formatLongPeriod } from "@/lib/format";
import { cn } from "@/lib/utils";

import { resendReportAction } from "./actions";
import {
  attachmentName,
  previewHref,
  recipientsLabel,
  resendBlockedReason,
  type PreviewClient,
} from "./preview";

/** How long the "Relatório reenviado" toast stays. */
const TOAST_MS = 6000;

type ResendOutcome = { status: "sent" } | { status: "failed"; message: string };

type PreviewWorkspaceProps = {
  client: PreviewClient;
  clients: { id: number; name: string }[];
  period: string;
  periods: string[];
  /** The report iframe, rendered on the server. */
  children: React.ReactNode;
};

/**
 * Frame "Pré-visualizar": the light canvas with the report, the floating
 * toolbar (client, month, "Reenviar") and the attachment label. Resending
 * goes through "Confirmar reenvio", then "Enviado" (toast) or "Falhou" (alert).
 */
export function PreviewWorkspace({ client, clients, period, periods, children }: PreviewWorkspaceProps) {
  const router = useRouter();
  const labelId = useId();
  const [dialogOpen, setDialogOpen] = useState(false);
  const [outcome, setOutcome] = useState<ResendOutcome | null>(null);
  const [pending, startTransition] = useTransition();
  const blockedReason = resendBlockedReason(client);
  const periodLabel = formatLongPeriod(period);

  useEffect(() => {
    if (outcome?.status !== "sent") {
      return;
    }
    const timer = setTimeout(() => setOutcome(null), TOAST_MS);
    return () => clearTimeout(timer);
  }, [outcome]);

  function resend() {
    setOutcome(null);
    startTransition(async () => {
      const { error } = await resendReportAction(client.id, period);
      setDialogOpen(false);
      setOutcome(error === null ? { status: "sent" } : { status: "failed", message: error });
    });
  }

  return (
    <>
      {outcome?.status === "failed" && (
        <ResendFailedAlert message={outcome.message} onRetry={() => setDialogOpen(true)} />
      )}

      <div className="relative flex min-h-0 flex-1 flex-col overflow-hidden rounded-2xl bg-[#f1ece7]">
        {/* Below the toolbar: with the email's 16px margin, the report starts 92px down. */}
        <div className="min-h-0 flex-1 pt-[76px]">{children}</div>

        <div className="absolute top-4 left-1/2 flex -translate-x-1/2 items-center gap-1.5 rounded-full border border-glass-border bg-popover p-1.5 shadow-glass-control backdrop-blur-md backdrop-saturate-180">
          <ToolbarSelect
            label="Cliente"
            width="w-[230px]"
            value={String(client.id)}
            options={clients.map((c) => ({ value: String(c.id), label: c.name }))}
            onChange={(value) => router.push(previewHref(Number(value), period))}
          />
          <ToolbarSelect
            label="Mês"
            width="w-[190px]"
            value={period}
            options={periods.map((p) => ({ value: p, label: formatLongPeriod(p) }))}
            onChange={(value) => router.push(previewHref(client.id, value))}
          />
          <div aria-hidden className="h-5 w-px bg-glass-border" />

          <AlertDialog
            open={dialogOpen}
            // Stays open until the API answers.
            onOpenChange={(open) => !pending && setDialogOpen(open)}
          >
            <AlertDialogTrigger asChild>
              <Button disabled={blockedReason !== null} aria-describedby={blockedReason ? labelId : undefined}>
                <Send aria-hidden />
                Reenviar
              </Button>
            </AlertDialogTrigger>
            <AlertDialogContent className="w-[420px]">
              <AlertDialogHeader>
                <AlertDialogTitle>
                  Reenviar o relatório de {periodLabel} para {client.name}?
                </AlertDialogTitle>
                <AlertDialogDescription>Os destinatários vão receber o email de novo.</AlertDialogDescription>
              </AlertDialogHeader>
              <AlertDialogFooter>
                <AlertDialogCancel disabled={pending}>Cancelar</AlertDialogCancel>
                <AlertDialogAction
                  disabled={pending}
                  onClick={(event) => {
                    event.preventDefault();
                    resend();
                  }}
                >
                  {pending ? "Reenviando…" : "Reenviar"}
                </AlertDialogAction>
              </AlertDialogFooter>
            </AlertDialogContent>
          </AlertDialog>
        </div>

        <AttachmentLabel
          id={labelId}
          name={attachmentName(client.slug, period)}
          note={blockedReason ?? `para ${recipientsLabel(client.recipientCount)}`}
        />
      </div>

      <div aria-live="polite" className="fixed top-6 right-6 z-50">
        {outcome?.status === "sent" && (
          <ResendToast
            description={`${client.name} · ${periodLabel} · ${recipientsLabel(client.recipientCount)}`}
            onClose={() => setOutcome(null)}
          />
        )}
      </div>
    </>
  );
}

/** Frame "Pré-visualizar / Falhou": the API's error message, and a way to try again. */
function ResendFailedAlert({ message, onRetry }: { message: string; onRetry: () => void }) {
  return (
    <Alert variant="destructive" className="flex items-center gap-3 px-4 py-3.5">
      <CircleAlert aria-hidden className="size-4 shrink-0" />
      <div className="flex min-w-0 flex-1 flex-col gap-0.5">
        <AlertTitle className="text-body font-medium">Não foi possível reenviar o relatório</AlertTitle>
        <AlertDescription className="text-body-small break-words text-muted-foreground">
          {message}
        </AlertDescription>
      </div>
      <Button variant="outline" size="sm" className="text-foreground" onClick={onRetry}>
        <RefreshCw aria-hidden />
        Tentar de novo
      </Button>
    </Alert>
  );
}

/** Frame "Pré-visualizar / Enviado" (Figma "Toast", variant success). */
function ResendToast({ description, onClose }: { description: string; onClose: () => void }) {
  return (
    <div
      role="status"
      className="flex w-[380px] items-start gap-3 rounded-[18px] border border-glass-border bg-popover py-3.5 pr-3 pl-4 shadow-glass-control backdrop-blur-md backdrop-saturate-180"
    >
      <CircleCheck aria-hidden className="mt-0.5 size-4 shrink-0 text-success" />
      <div className="flex min-w-0 flex-1 flex-col gap-0.5">
        <p className="text-body font-medium text-foreground">Relatório reenviado</p>
        <p className="text-body-small text-muted-foreground">{description}</p>
      </div>
      <button
        type="button"
        onClick={onClose}
        aria-label="Fechar"
        className="mt-0.5 rounded-full text-muted-foreground outline-none hover:text-foreground focus-visible:ring-3 focus-visible:ring-ring/50"
      >
        <X aria-hidden className="size-4" />
      </button>
    </div>
  );
}

type ToolbarSelectProps = {
  label: string;
  width: string;
  value: string;
  options: { value: string; label: string }[];
  onChange: (value: string) => void;
};

/** Figma: "Select" inside the toolbar (pill, no visible label). */
function ToolbarSelect({ label, width, value, options, onChange }: ToolbarSelectProps) {
  // Shown by us, not by Radix, so the server render already has the text.
  const selectedLabel = options.find((option) => option.value === value)?.label;

  return (
    <Select value={value} onValueChange={onChange}>
      <SelectTrigger
        aria-label={label}
        className={cn(
          "h-9 rounded-full border-0 bg-input pr-3 pl-4 text-body text-foreground data-[size=default]:h-9 dark:bg-input dark:hover:bg-input/80 [&_svg]:text-foreground *:data-[slot=select-value]:block *:data-[slot=select-value]:truncate",
          width,
        )}
      >
        <SelectValue>{selectedLabel}</SelectValue>
      </SelectTrigger>
      <SelectContent position="popper" align="start">
        {options.map((option) => (
          <SelectItem key={option.value} value={option.value}>
            {option.label}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  );
}

type AttachmentLabelProps = {
  name: string;
  note: string;
  id?: string;
};

/** Figma: "Anexo (Liquid Glass)". The PDF's size is not known before sending. */
function AttachmentLabel({ name, note, id }: AttachmentLabelProps) {
  return (
    <p
      id={id}
      className="absolute bottom-4 left-4 flex max-w-[calc(100%-2rem)] items-center gap-2 rounded-full border border-glass-border bg-popover py-2 pr-3.5 pl-3 text-caption shadow-glass-control backdrop-blur-md backdrop-saturate-180"
    >
      <FileText aria-hidden className="size-4 shrink-0 text-foreground" />
      <span className="truncate font-medium text-foreground">{name}</span>
      <span className="shrink-0 text-muted-foreground">· {note}</span>
    </p>
  );
}
