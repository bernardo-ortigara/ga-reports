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

function normalizeName(text: string): string {
  return text
    .normalize("NFD")
    .replace(/\p{Diacritic}/gu, "")
    .toLocaleLowerCase("pt-BR")
    .trim();
}

/** Whether `name` contains `query`, ignoring case and accents. */
export function matchesName(name: string, query: string): boolean {
  return normalizeName(name).includes(normalizeName(query));
}
