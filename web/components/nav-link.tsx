"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

type NavLinkProps = {
  href: string;
  children: React.ReactNode;
};

/** Sidebar link, highlighted on its page and on the pages below it. */
export function NavLink({ href, children }: NavLinkProps) {
  const pathname = usePathname();
  const active = pathname === href || pathname.startsWith(`${href}/`);

  return (
    <Link
      href={href}
      aria-current={active ? "page" : undefined}
      className="group flex h-[34px] w-full items-center gap-2.5 rounded-lg px-2.5 text-body font-medium text-muted-foreground transition-colors hover:bg-glass hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none aria-[current=page]:bg-glass-border aria-[current=page]:text-foreground"
    >
      {children}
    </Link>
  );
}
