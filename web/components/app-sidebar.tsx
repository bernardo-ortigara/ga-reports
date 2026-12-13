import { Eye, History, Users } from "lucide-react";
import { Suspense } from "react";

import { Logo } from "@/components/logo";
import { NavLink } from "@/components/nav-link";
import { UserMenu, UserMenuSkeleton } from "@/components/user-menu";

const items = [
  { href: "/clientes", label: "Clientes", icon: Users },
  { href: "/historico", label: "Histórico", icon: History },
  { href: "/pre-visualizar", label: "Pré-visualizar", icon: Eye },
];

/** Floating Liquid Glass sidebar (Figma: Sidebar, frame "Clientes"). */
export function AppSidebar() {
  return (
    <aside className="flex h-full flex-col rounded-[20px] border border-glass-border bg-glass px-4 pt-5 pb-4 shadow-glass-panel backdrop-blur-xl backdrop-saturate-180">
      <Logo className="pt-1 pb-6 pl-2.5" />
      <nav aria-label="Navegação principal">
        <ul className="flex flex-col gap-0.5">
          {items.map(({ href, label, icon: Icon }) => (
            <li key={href}>
              <NavLink href={href}>
                <Icon
                  aria-hidden
                  className="size-4 group-aria-[current=page]:text-primary"
                />
                {label}
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>
      <div className="mt-auto border-t border-glass-border pt-4">
        <Suspense fallback={<UserMenuSkeleton />}>
          <UserMenu />
        </Suspense>
      </div>
    </aside>
  );
}
