"use client";

import Image from "next/image";

import { Button } from "@/components/ui/button";
import { authClient } from "@/lib/auth-client";

type GoogleSignInButtonProps = {
  label: string;
};

/** Glass "Entrar com Google" button (Figma: Button / Entrar com Google). */
export function GoogleSignInButton({ label }: GoogleSignInButtonProps) {
  return (
    <Button
      variant="secondary"
      className="h-11 w-full border-glass-border shadow-glass-control backdrop-blur-md backdrop-saturate-180"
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
