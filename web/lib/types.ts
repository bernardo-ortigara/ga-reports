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
