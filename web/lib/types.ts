export type Recipient = {
  id: number;
  email: string;
};

export type Client = {
  id: number;
  name: string;
  slug: string;
  ga_property_id: string;
  active: boolean;
  recipients: Recipient[];
};