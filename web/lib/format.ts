// Pure formatting helpers, safe on the server and in the browser.

const monthYear = new Intl.DateTimeFormat("pt-BR", {
  month: "short",
  year: "numeric",
  timeZone: "UTC",
});

/** "2026-11" → "nov. 2026" (Intl alone gives "nov. de 2026"). */
export function formatPeriod(period: string): string {
  const [year, month] = period.split("-").map(Number);
  const parts = monthYear.formatToParts(new Date(Date.UTC(year, month - 1, 1)));
  const part = (type: Intl.DateTimeFormatPartTypes) =>
    parts.find((p) => p.type === type)?.value ?? "";
  return `${part("month")} ${part("year")}`;
}

const longMonthYear = new Intl.DateTimeFormat("pt-BR", {
  month: "long",
  year: "numeric",
  timeZone: "UTC",
});

/** "2026-09" → "setembro de 2026" */
export function formatLongPeriod(period: string): string {
  const [year, month] = period.split("-").map(Number);
  return longMonthYear.format(new Date(Date.UTC(year, month - 1, 1)));
}

const dateTime = new Intl.DateTimeFormat("pt-BR", {
  day: "2-digit",
  month: "2-digit",
  year: "numeric",
  hour: "2-digit",
  minute: "2-digit",
  hourCycle: "h23",
  timeZone: "America/Sao_Paulo",
});

/** "2026-11-05T11:00:00Z" → "05/11/2026 08:00" (Brasília time; Intl alone adds a comma). */
export function formatDateTime(isoDate: string): string {
  const parts = dateTime.formatToParts(new Date(isoDate));
  const part = (type: Intl.DateTimeFormatPartTypes) =>
    parts.find((p) => p.type === type)?.value ?? "";
  return `${part("day")}/${part("month")}/${part("year")} ${part("hour")}:${part("minute")}`;
}

const longDate = new Intl.DateTimeFormat("pt-BR", {
  dateStyle: "long",
  timeZone: "America/Sao_Paulo",
});

/** "2026-11-05T12:00:00Z" → "5 de novembro de 2026" (Brasília time). */
export function formatLongDate(isoDate: string): string {
  return longDate.format(new Date(isoDate));
}

function normalizeName(text: string): string {
  return text
    .normalize("NFD")
    .replace(/\p{Diacritic}/gu, "")
    .toLocaleLowerCase("pt-BR")
    .trim();
}

/** "Padaria Pão Quente!" → "padaria-pao-quente" (the API accepts up to 100 characters). */
export function slugify(text: string): string {
  return normalizeName(text)
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 100)
    .replace(/-+$/, "");
}

/** Whether `name` contains `query`, ignoring case and accents. */
export function matchesName(name: string, query: string): boolean {
  return normalizeName(name).includes(normalizeName(query));
}

/** "Marina Souza" → "MS". With no name, the first letter of the email. */
export function initials(name: string | null | undefined, email: string): string {
  const words = (name ?? "").trim().split(/\s+/).filter(Boolean);
  if (words.length === 0) {
    return email.charAt(0).toLocaleUpperCase("pt-BR");
  }
  const first = words[0].charAt(0);
  const last = words.length > 1 ? words[words.length - 1].charAt(0) : "";
  return `${first}${last}`.toLocaleUpperCase("pt-BR");
}
