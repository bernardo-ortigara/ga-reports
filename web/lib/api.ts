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

export async function apiFetch<T>(path: string): Promise<T> {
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
  const response = await fetch(`${baseUrl}${path}`, {
    cache: "no-store",
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!response.ok) {
    throw new Error(`API error ${response.status} on ${path}`);
  }

  return response.json() as Promise<T>;
}