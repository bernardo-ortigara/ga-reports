import "server-only";

import { connection } from "next/server";

export async function apiFetch<T>(path:string): Promise<T> {
    await connection();
    const baseUrl = process.env.API_URL;
    if(!baseUrl){
        throw new Error("API_URL is not set");
    }
    const response = await fetch(`${baseUrl}${path}`, { cache: "no-store" });
    if (!response.ok) {
        throw new Error(`API error ${response.status} on ${path}`);
    }

    return response.json() as Promise<T>;
}

