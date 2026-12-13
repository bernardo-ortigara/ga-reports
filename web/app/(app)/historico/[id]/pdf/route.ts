import { NextResponse } from "next/server";

import { ApiError, apiFetch } from "@/lib/api";
import type { PdfLink } from "@/lib/types";

function notFound() {
  return new NextResponse("PDF não encontrado", {
    status: 404,
    headers: { "Content-Type": "text/plain; charset=utf-8" },
  });
}

/**
 * "Abrir PDF": asks the API for a signed link (valid for 5 minutes) and
 * redirects the new tab to it. The browser never calls the API.
 */
export async function GET(_request: Request, { params }: RouteContext<"/historico/[id]/pdf">) {
  const { id } = await params;
  if (!/^[1-9]\d*$/.test(id)) {
    return notFound();
  }

  let link: PdfLink;
  try {
    link = await apiFetch<PdfLink>(`/runs/${id}/pdf`);
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) {
      return notFound();
    }
    throw error; // Includes apiFetch's redirect to /login.
  }

  const response = NextResponse.redirect(link.url, 302);
  response.headers.set("Cache-Control", "no-store");
  return response;
}
