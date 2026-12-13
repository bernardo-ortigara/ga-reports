// The preview lives in the URL: /pre-visualizar?client=…&period=…
// Pure helpers, safe on the server and in the browser.

import type { Client } from "@/lib/types";

/** How many finished months the "Mês" select offers. */
const MONTHS = 12;

type SearchParams = Record<string, string | string[] | undefined>;

/** What the preview toolbar needs to know about the chosen client. */
export type PreviewClient = {
  id: number;
  name: string;
  slug: string;
  active: boolean;
  recipientCount: number;
};

const currentMonth = new Intl.DateTimeFormat("en-CA", {
  year: "numeric",
  month: "2-digit",
  timeZone: "America/Sao_Paulo",
});

function first(value: string | string[] | undefined): string | undefined {
  return Array.isArray(value) ? value[0] : value;
}

/**
 * The 12 months before the current one, newest first, as YYYY-MM.
 * "Current" is Brasília time, like the 5th-of-the-month job.
 */
export function previewPeriods(now: Date): string[] {
  const parts = currentMonth.formatToParts(now);
  const year = Number(parts.find((p) => p.type === "year")?.value);
  const month = Number(parts.find((p) => p.type === "month")?.value);
  return Array.from({ length: MONTHS }, (_, index) => {
    const date = new Date(Date.UTC(year, month - 2 - index, 1));
    return `${date.getUTCFullYear()}-${String(date.getUTCMonth() + 1).padStart(2, "0")}`;
  });
}

/**
 * The client and month to show. An unknown client falls back to the first
 * active one by name (the API lists clients by name), or the first client if
 * none is active; a month outside the options falls back to the last one.
 */
export function choosePreview(
  searchParams: SearchParams,
  clients: Client[],
  periods: string[],
): { client: Client; period: string } {
  const clientParam = first(searchParams.client);
  const periodParam = first(searchParams.period);
  const client =
    clients.find((c) => String(c.id) === clientParam) ??
    clients.find((c) => c.active) ??
    clients[0];
  const period = periodParam && periods.includes(periodParam) ? periodParam : periods[0];
  return { client, period };
}

export function toPreviewClient(client: Client): PreviewClient {
  return {
    id: client.id,
    name: client.name,
    slug: client.slug,
    active: client.active,
    recipientCount: client.recipients.length,
  };
}

export function previewHref(clientId: number, period: string): string {
  return `/pre-visualizar?${new URLSearchParams({ client: String(clientId), period })}`;
}

/** Same name as the email attachment (ReportRunner.send_report). */
export function attachmentName(slug: string, period: string): string {
  return `relatorio-${slug}-${period}.pdf`;
}

/** "1 destinatário", "3 destinatários". */
export function recipientsLabel(count: number): string {
  return `${count} ${count === 1 ? "destinatário" : "destinatários"}`;
}

/** Why "Reenviar" is off for this client, or null when it can be resent. */
export function resendBlockedReason(client: PreviewClient): string | null {
  if (!client.active) {
    return "Cliente inativo: reenvio desativado";
  }
  if (client.recipientCount === 0) {
    return "Cliente sem destinatários: reenvio desativado";
  }
  return null;
}
