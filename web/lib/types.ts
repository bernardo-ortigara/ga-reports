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
