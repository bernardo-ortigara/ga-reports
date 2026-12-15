import { CircleHelp, Eye, History, Users, type LucideIcon } from "lucide-react";
import { Suspense } from "react";

import { Logo } from "@/components/logo";
import { NavLink } from "@/components/nav-link";
import { UserMenu, UserMenuSkeleton } from "@/components/user-menu";

type NavItem = { href: string; label: string; icon: LucideIcon };

const workItems: NavItem[] = [
  { href: "/clientes", label: "Clientes", icon: Users },
  { href: "/historico", label: "Histórico", icon: History },
  { href: "/pre-visualizar", label: "Pré-visualizar", icon: Eye },
];

/** Below the work screens, separated from them. */
const helpItems: NavItem[] = [{ href: "/ajuda", label: "Ajuda", icon: CircleHelp }];

/** Floating glass sidebar (Figma: Sidebar, page "V2"). Same glass as the content surfaces. */
export function AppSidebar() {
  return (
    <aside className="flex h-full flex-col rounded-[20px] border border-glass-border bg-glass px-4 pt-5 pb-4 shadow-glass-surface backdrop-blur-lg backdrop-saturate-150">
      <Logo className="pt-1 pb-6 pl-2.5" />
      <nav aria-label="Navegação principal" className="flex flex-col gap-3">
        <NavList items={workItems} />
        <div className="border-t border-glass-border pt-3">
          <NavList items={helpItems} />
        </div>
      </nav>
      <div className="mt-auto border-t border-glass-border pt-4">
        <Suspense fallback={<UserMenuSkeleton />}>
          <UserMenu />
        </Suspense>
      </div>
    </aside>
  );
}

function NavList({ items }: { items: NavItem[] }) {
  return (
    <ul className="flex flex-col gap-0.5">
      {items.map(({ href, label, icon: Icon }) => (
        <li key={href}>
          <NavLink href={href}>
            <Icon aria-hidden className="size-4 group-aria-[current=page]:text-primary" />
            {label}
          </NavLink>
        </li>
      ))}
    </ul>
  );
}
