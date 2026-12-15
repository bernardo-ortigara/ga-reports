import { Skeleton } from "@/components/ui/skeleton";

/**
 * Without this file, clientes/loading.tsx (the list's table skeleton)
 * would show while a client loads.
 */
export default function ClientLoading() {
  return (
    <div className="flex flex-col gap-6" aria-busy="true">
      <div className="flex flex-col gap-1">
        <Skeleton className="mb-1 h-3 w-16" />
        <Skeleton className="h-8 w-60" />
        <Skeleton className="h-3 w-72" />
      </div>
      <div className="flex items-start gap-6">
        {["h-[280px]", "h-[200px]"].map((height) => (
          <div
            key={height}
            className={`flex min-w-0 flex-1 flex-col gap-5 rounded-2xl border border-border bg-card shadow-glass-surface backdrop-blur-lg backdrop-saturate-150 p-6 ${height}`}
          >
            <Skeleton className="h-4 w-40" />
            <Skeleton className="h-9 w-full" />
            <Skeleton className="h-9 w-full" />
          </div>
        ))}
      </div>
    </div>
  );
}
