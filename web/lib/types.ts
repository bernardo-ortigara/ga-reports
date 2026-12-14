export type Recipient = {
  id: number;
  email: string;
};

export type RunStatus = "sent" | "failed" | "pending";

/** The client's report run with the most recent period, any status. */
export type LastRun = {
  /** YYYY-MM */
  period: string;
  status: RunStatus;
  /** ISO 8601 */
  attempted_at: string;
  /** ISO 8601; null unless the report was sent. */
  sent_at: string | null;
};

export type Client = {
  id: number;
  name: string;
  slug: string;
  ga_property_id: string;
  active: boolean;
  recipients: Recipient[];
  last_run: LastRun | null;
};

/** One report run, as GET /runs lists it. */
export type Run = {
  id: number;
  /** YYYY-MM */
  period: string;
  status: RunStatus;
  client_id: number;
  client_name: string;
  /** ISO 8601 */
  attempted_at: string;
  /** ISO 8601; null unless the report was sent. */
  sent_at: string | null;
  error: string | null;
  has_pdf: boolean;
};

export type RunPage = {
  items: Run[];
  /** Runs matching the filters, across all pages. */
  total: number;
};

/** A signed, read-only link to a report PDF, valid for 5 minutes. */
export type PdfLink = {
  url: string;
};

/** GET /settings: install settings shown on the help page. */
export type Settings = {
  service_account_email: string;
};
