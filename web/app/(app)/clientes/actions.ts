"use server";

import { revalidatePath } from "next/cache";
import { redirect, unstable_rethrow } from "next/navigation";

import { ApiError, apiFetch } from "@/lib/api";
import type { Client } from "@/lib/types";

// Each action reaches the API only through apiFetch, which sends the user
// to /login without a session; the API checks the signed token again.

const CLIENT_FIELDS = ["name", "slug", "ga_property_id", "recipients"] as const;

export type ClientField = (typeof CLIENT_FIELDS)[number];

export type ClientFormState = {
  fieldErrors: Partial<Record<ClientField, string>>;
  /** An error that belongs to no field (API down, unexpected answer). */
  formError: string | null;
};

const SAVE_FAILED = "Não foi possível salvar. Verifique a conexão e tente de novo.";

function isClientField(value: unknown): value is ClientField {
  return CLIENT_FIELDS.includes(value as ClientField);
}

function isClientId(value: unknown): value is number {
  return Number.isSafeInteger(value) && (value as number) > 0;
}

function readClientForm(formData: FormData) {
  return {
    name: String(formData.get("name") ?? ""),
    ga_property_id: String(formData.get("ga_property_id") ?? ""),
    recipients: formData.getAll("recipients").map(String),
  };
}

/** Turns the API's 409 and 422 answers into messages under each field. */
function toFormState(error: unknown): ClientFormState {
  if (error instanceof ApiError) {
    if (error.status === 409 && typeof error.detail === "string") {
      return { fieldErrors: { slug: error.detail }, formError: null };
    }
    if (error.status === 422 && Array.isArray(error.detail)) {
      const fieldErrors: ClientFormState["fieldErrors"] = {};
      for (const issue of error.detail) {
        const field = issue.loc[1];
        if (isClientField(field) && !fieldErrors[field]) {
          fieldErrors[field] = issue.msg;
        }
      }
      if (Object.keys(fieldErrors).length > 0) {
        return { fieldErrors, formError: null };
      }
    }
    if (error.status === 404) {
      return { fieldErrors: {}, formError: "Este cliente não existe mais." };
    }
  }
  console.error(error);
  return { fieldErrors: {}, formError: SAVE_FAILED };
}

export async function createClientAction(
  _state: ClientFormState,
  formData: FormData,
): Promise<ClientFormState> {
  let client: Client;
  try {
    client = await apiFetch<Client>("/clients", {
      method: "POST",
      body: { ...readClientForm(formData), slug: String(formData.get("slug") ?? "") },
    });
  } catch (error) {
    unstable_rethrow(error);
    return toFormState(error);
  }
  revalidatePath("/clientes", "layout");
  redirect(`/clientes/${client.id}`);
}

/** Bound to the client's id by the page. The slug is never sent. */
export async function updateClientAction(
  clientId: number,
  _state: ClientFormState,
  formData: FormData,
): Promise<ClientFormState> {
  if (!isClientId(clientId)) {
    return { fieldErrors: {}, formError: SAVE_FAILED };
  }
  try {
    await apiFetch<Client>(`/clients/${clientId}`, {
      method: "PATCH",
      body: readClientForm(formData),
    });
  } catch (error) {
    unstable_rethrow(error);
    return toFormState(error);
  }
  revalidatePath("/clientes", "layout");
  redirect("/clientes");
}

/** Deactivates or reactivates; the client's other fields are not touched. */
export async function setClientActiveAction(
  clientId: number,
  active: boolean,
): Promise<{ error: string | null }> {
  if (!isClientId(clientId) || typeof active !== "boolean") {
    return { error: SAVE_FAILED };
  }
  try {
    await apiFetch<Client>(`/clients/${clientId}`, { method: "PATCH", body: { active } });
  } catch (error) {
    unstable_rethrow(error);
    console.error(error);
    return { error: SAVE_FAILED };
  }
  revalidatePath("/clientes", "layout");
  return { error: null };
}
