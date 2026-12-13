import { headers } from "next/headers";
import { redirect } from "next/navigation";

import { SignOutButton } from "@/components/sign-out-button";
import { Skeleton } from "@/components/ui/skeleton";
import { auth } from "@/lib/auth";
import { initials } from "@/lib/format";

/** Sidebar footer (Figma: Sidebar > User): who is signed in, and "Sair". */
export async function UserMenu() {
  const session = await auth.api.getSession({ headers: await headers() });
  if (!session) {
    redirect("/login");
  }
  const { name, email } = session.user;

  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center gap-2.5 px-1.5">
        <span
          aria-hidden
          className="flex size-7 shrink-0 items-center justify-center rounded-full border border-border bg-muted text-caption font-medium text-muted-foreground"
        >
          {initials(name, email)}
        </span>
        <p className="min-w-0 flex-1 truncate text-caption text-muted-foreground" title={email}>
          {email}
        </p>
      </div>
      <SignOutButton />
    </div>
  );
}

/** Same size as UserMenu while the session loads. */
export function UserMenuSkeleton() {
  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center gap-2.5 px-1.5">
        <Skeleton className="size-7 rounded-full" />
        <Skeleton className="h-3 flex-1" />
      </div>
      <Skeleton className="h-8 w-full rounded-full" />
    </div>
  );
}
