import { ChevronLeft } from "lucide-react";
import Link from "next/link";

type ClientPageHeaderProps = {
  title: string;
  subtitle: string;
  action?: React.ReactNode;
};

/** Header of the "Cliente" frames: back link to the list, title, subtitle. */
export function ClientPageHeader({ title, subtitle, action }: ClientPageHeaderProps) {
  return (
    <header className="flex items-end gap-4">
      <div className="flex min-w-0 flex-1 flex-col gap-1">
        <Link
          href="/clientes"
          className="flex w-fit items-center gap-1 rounded-sm pb-1 text-body-small text-muted-foreground transition-colors hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none"
        >
          <ChevronLeft aria-hidden className="size-4" />
          Clientes
        </Link>
        <h1 className="truncate text-title-page text-foreground">{title}</h1>
        <p className="text-body-small text-muted-foreground">{subtitle}</p>
      </div>
      {action}
    </header>
  );
}
