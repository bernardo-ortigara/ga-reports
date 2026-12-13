import { cn } from "@/lib/utils";

type LogoProps = {
  /** sm: sidebar (18px). lg: login (44px). */
  size?: "sm" | "lg";
  as?: "p" | "h1";
  className?: string;
};

/** Typographic logo (Figma: Logo): "GA" in foreground, "Reports" muted. */
export function Logo({ size = "sm", as: Tag = "p", className }: LogoProps) {
  return (
    <Tag
      className={cn(
        "text-foreground",
        size === "lg" ? "text-display" : "text-title-brand",
        className,
      )}
    >
      GA <span className="text-muted-foreground">Reports</span>
    </Tag>
  );
}
