import { Inbox } from "lucide-react";

type EmptyStateProps = {
  title: string;
  description: string;
  action?: React.ReactNode;
};

/** Figma: "Empty state" (icon, title, description, optional action). */
export function EmptyState({ title, description, action }: EmptyStateProps) {
  return (
    <div className="flex w-[480px] max-w-full flex-col items-center gap-4 rounded-[18px] border border-dashed border-border px-12 py-14">
      <div className="flex size-12 items-center justify-center rounded-full bg-muted">
        <Inbox aria-hidden className="size-5 text-foreground" />
      </div>
      <div className="flex w-full flex-col items-center gap-1.5 text-center">
        <h2 className="text-title-section text-foreground">{title}</h2>
        <p className="text-body-small text-muted-foreground">{description}</p>
      </div>
      {action}
    </div>
  );
}
