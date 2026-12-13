"use client";

import { LogOut } from "lucide-react";
import { useRouter } from "next/navigation";

import { Button } from "@/components/ui/button";
import { authClient } from "@/lib/auth-client";

/** "Sair" in the sidebar footer: ends the session, then goes to /login. */
export function SignOutButton() {
  const router = useRouter();

  async function signOut() {
    await authClient.signOut();
    router.push("/login");
  }

  return (
    <Button
      variant="ghost"
      size="sm"
      className="w-full justify-start pr-3.5 pl-2.5 text-muted-foreground"
      onClick={signOut}
    >
      <LogOut aria-hidden />
      Sair
    </Button>
  );
}
