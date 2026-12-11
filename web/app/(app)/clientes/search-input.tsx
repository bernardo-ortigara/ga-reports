import { Search } from "lucide-react";

import { Input } from "@/components/ui/input";

/** "Buscar por nome" field (Figma: Input with search icon, 320px). */
export function SearchInput(props: React.ComponentProps<typeof Input>) {
  return (
    <div className="relative w-80">
      <Search
        aria-hidden
        className="pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground"
      />
      <Input
        type="text"
        placeholder="Buscar por nome"
        aria-label="Buscar por nome"
        className="pl-9"
        {...props}
      />
    </div>
  );
}
