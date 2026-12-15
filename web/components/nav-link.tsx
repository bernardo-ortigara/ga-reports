"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Suspense } from "react";

type NavLinkProps = {
  href: string;
  children: React.ReactNode;
};

/**
 * Sidebar link, highlighted on its page and on the pages below it.
 *
 * On dynamic routes (/clientes/[id]) the pathname is only known at request
 * time, so the prerendered shell shows the link without the highlight and
 * the active state streams in (Cache Components needs the Suspense).
 */
export function NavLink(props: NavLinkProps) {
  return (
    <Suspense fallback={<NavLinkBase {...props} active={false} />}>
      <ActiveNavLink {...props} />
    </Suspense>
  );
}

function ActiveNavLink(props: NavLinkProps) {
  const pathname = usePathname();
  const active = pathname === props.href || pathname.startsWith(`${props.href}/`);
  return <NavLinkBase {...props} active={active} />;
}

function NavLinkBase({ href, children, active }: NavLinkProps & { active: boolean }) {
  return (
    <Link
      href={href}
      aria-current={active ? "page" : undefined}
      className="group flex h-[34px] w-full items-center gap-2.5 rounded-lg px-2.5 text-body font-medium text-muted-foreground transition-colors hover:bg-muted hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none aria-[current=page]:bg-glass-border aria-[current=page]:text-foreground"
    >
      {children}
    </Link>
  );
}
