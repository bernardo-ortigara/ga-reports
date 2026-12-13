"use server";

import { revalidatePath } from "next/cache";
import { unstable_rethrow } from "next/navigation";

import { ApiError, apiFetch } from "@/lib/api";
import type { Run } from "@/lib/types";

// Reaches the API only through apiFetch, which sends the user to /login
// without a session; the API checks the signed token again.

const PERIOD = /^\d{4}-(0[1-9]|1[0-2])$/;
const RESEND_FAILED = "Não foi possível reenviar. Verifique a conexão e tente de novo.";

export type ResendResult = { error: string | null };

function isClientId(value: unknown): value is number {
  return Number.isSafeInteger(value) && (value as number) > 0;
}

/** The API's message for a refused or failed resend. */
function toMessage(error: ApiError): string {
  if (error.status === 404) {
    return "Este cliente não existe mais.";
  }
  if (typeof error.detail === "string") {
    // 409 (inactive, no recipients) and 502 (the sending error).
    return error.detail;
  }
  if (Array.isArray(error.detail) && error.detail.length > 0) {
    return error.detail[0].msg;
  }
  return RESEND_FAILED;
}

/** Sends the month's report to the client's recipients again (POST /clients/{id}/resend). */
export async function resendReportAction(clientId: number, period: string): Promise<ResendResult> {
  if (!isClientId(clientId) || typeof period !== "string" || !PERIOD.test(period)) {
    return { error: RESEND_FAILED };
  }
  try {
    await apiFetch<Run>(`/clients/${clientId}/resend`, { method: "POST", body: { period } });
  } catch (error) {
    unstable_rethrow(error);
    if (!(error instanceof ApiError)) {
      console.error(error);
      return { error: RESEND_FAILED };
    }
    if (error.status === 502) {
      // The failure was recorded (unless the month was already sent).
      revalidatePath("/historico", "layout");
      revalidatePath("/clientes", "layout");
    }
    return { error: toMessage(error) };
  }
  revalidatePath("/historico", "layout");
  revalidatePath("/clientes", "layout");
  return { error: null };
}
