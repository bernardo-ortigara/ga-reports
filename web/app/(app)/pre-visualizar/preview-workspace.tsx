"use client";

import { FileText } from "lucide-react";
import { useRouter } from "next/navigation";

import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { formatLongPeriod } from "@/lib/format";
import { cn } from "@/lib/utils";

import {
  attachmentName,
  previewHref,
  recipientsLabel,
  type PreviewClient,
} from "./preview";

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
 * toolbar (client, month) and the attachment label.
 */
export function PreviewWorkspace({ client, clients, period, periods, children }: PreviewWorkspaceProps) {
  const router = useRouter();

  return (
    <div className="relative flex min-h-0 flex-1 flex-col overflow-hidden rounded-2xl bg-[#f1ece7]">
      {/* Below the toolbar: with the email's 16px margin, the report starts 92px down. */}
      <div className="min-h-0 flex-1 pt-[76px]">{children}</div>

      <div className="absolute top-4 left-1/2 flex -translate-x-1/2 items-center gap-1.5 rounded-full border border-glass-border bg-popover p-1.5 shadow-glass-control backdrop-blur-xl">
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
      </div>

      <AttachmentLabel name={attachmentName(client.slug, period)} note={`para ${recipientsLabel(client.recipientCount)}`} />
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
      className="absolute bottom-4 left-4 flex max-w-[calc(100%-2rem)] items-center gap-2 rounded-full border border-glass-border bg-popover py-2 pr-3.5 pl-3 text-caption shadow-glass-control backdrop-blur-xl"
    >
      <FileText aria-hidden className="size-4 shrink-0 text-foreground" />
      <span className="truncate font-medium text-foreground">{name}</span>
      <span className="shrink-0 text-muted-foreground">· {note}</span>
    </p>
  );
}
