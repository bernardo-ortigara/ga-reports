"use client";

import Image from "next/image";

import { Button } from "@/components/ui/button";
import { authClient } from "@/lib/auth-client";

type GoogleSignInButtonProps = {
  label: string;
};

/** Primary "Entrar com Google" button (Figma: Button / Entrar com Google, page "V2"). */
export function GoogleSignInButton({ label }: GoogleSignInButtonProps) {
  return (
    <Button
      className="h-12 w-full shadow-[0_8px_24px_-6px_#0000004d]"
      onClick={() =>
        authClient.signIn.social({
          provider: "google",
          callbackURL: "/clientes",
          errorCallbackURL: "/login",
        })
      }
    >
      <Image src="/google.svg" alt="" width={16} height={16} />
      {label}
    </Button>
  );
}
