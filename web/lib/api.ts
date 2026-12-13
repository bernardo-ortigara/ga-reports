import "server-only";

import { SignJWT } from "jose";
import { headers } from "next/headers";
import { redirect } from "next/navigation";
import { connection } from "next/server";

import { auth } from "@/lib/auth";

async function createApiToken(email: string): Promise<string> {
    const secret = process.env.API_JWT_SECRET;
    if (!secret) {
        throw new Error("API_JWT_SECRET is not set");
    }

    return new SignJWT({ email })
    .setProtectedHeader({ alg: "HS256" })
    .setExpirationTime("5m")
    .sign(new TextEncoder().encode(secret));
}

/** One item of FastAPI's 422 body: `loc` is like ["body", "slug"]. */
export type ValidationIssue = {
  loc: (string | number)[];
  msg: string;
};

/** A non-2xx answer from the API, with its status and the `detail` it sent. */
export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly detail: string | ValidationIssue[] | null,
    path: string,
  ) {
    super(`API error ${status} on ${path}`);
    this.name = "ApiError";
  }
}

type ApiFetchOptions = {
  method?: "GET" | "POST" | "PATCH";
  /** Sent as JSON. */
  body?: unknown;
};

async function readDetail(response: Response): Promise<ApiError["detail"]> {
  try {
    const data: unknown = await response.json();
    if (data && typeof data === "object" && "detail" in data) {
      return data.detail as ApiError["detail"];
    }
  } catch {
    // Not JSON: keep only the status.
  }
  return null;
}

/** Sends the request with a fresh signed token; throws ApiError on a non-2xx answer. */
async function apiRequest(
  path: string,
  { method = "GET", body }: ApiFetchOptions,
): Promise<Response> {
  await connection();
  const baseUrl = process.env.API_URL;
  if (!baseUrl) {
    throw new Error("API_URL is not set");
  }

  const session = await auth.api.getSession({ headers: await headers() });
  if (!session) {
    redirect("/login");
  }

  const token = await createApiToken(session.user.email);
  const requestHeaders: Record<string, string> = { Authorization: `Bearer ${token}` };
  if (body !== undefined) {
    requestHeaders["Content-Type"] = "application/json";
  }
  const response = await fetch(`${baseUrl}${path}`, {
    method,
    cache: "no-store",
    headers: requestHeaders,
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!response.ok) {
    throw new ApiError(response.status, await readDetail(response), path);
  }
  return response;
}

/** Calls the API and returns its JSON answer. */
export async function apiFetch<T>(path: string, options: ApiFetchOptions = {}): Promise<T> {
  const response = await apiRequest(path, options);
  return response.json() as Promise<T>;
}

/** Calls the API and returns its answer as text (like the report HTML). */
export async function apiFetchText(path: string, options: ApiFetchOptions = {}): Promise<string> {
  const response = await apiRequest(path, options);
  return response.text();
}
