import { type ReactNode } from "react";
import { ArrowDownRight, ArrowUpRight } from "lucide-react";
import { cn } from "@/lib/utils";

export function Reveal({
  children,
  delay = 0,
  className,
}: {
  children: ReactNode;
  delay?: number;
  className?: string;
}) {
  return (
    <div
      className={cn("animate-fade-up", className)}
      style={{ animationDelay: `${delay}ms` }}
    >
      {children}
    </div>
  );
}

export function Panel({
  title,
  subtitle,
  action,
  children,
  className,
}: {
  title: string;
  subtitle?: string;
  action?: ReactNode;
  children: ReactNode;
  className?: string;
}) {
  return (
    <section className={cn("glass panel-hover rounded-2xl p-5 sm:p-6", className)}>
      <header className="mb-5 flex items-start justify-between gap-4">
        <div>
          <h3 className="text-base font-semibold sm:text-lg">{title}</h3>
          {subtitle ? (
            <p className="mt-1 text-xs text-muted-foreground sm:text-sm">{subtitle}</p>
          ) : null}
        </div>
        {action}
      </header>
      {children}
    </section>
  );
}

type Tone = "neon" | "cyan" | "violet" | "amber" | "rose";

const toneRing: Record<Tone, string> = {
  neon: "text-neon",
  cyan: "text-cyan",
  violet: "text-violet",
  amber: "text-amber",
  rose: "text-rose",
};

export function MetricCard({
  label,
  value,
  unit,
  delta,
  deltaLabel,
  hint,
  tone = "neon",
  icon: Icon,
  invertDelta,
}: {
  label: string;
  value: string | number;
  unit?: string;
  delta?: number;
  deltaLabel?: string;
  hint?: string;
  tone?: Tone;
  icon: React.ComponentType<{ className?: string }>;
  invertDelta?: boolean;
}) {
  const good = delta === undefined ? true : invertDelta ? delta <= 0 : delta >= 0;
  const up = (delta ?? 0) >= 0;
  return (
    <article className="glass panel-hover group relative overflow-hidden rounded-2xl p-5">
      <div
        className={cn(
          "pointer-events-none absolute -right-12 -top-14 h-36 w-36 rounded-full opacity-25 blur-2xl transition-opacity duration-500 group-hover:opacity-60",
          tone === "neon" && "bg-neon",
          tone === "cyan" && "bg-cyan",
          tone === "violet" && "bg-violet",
          tone === "amber" && "bg-amber",
          tone === "rose" && "bg-rose",
        )}
      />
      <div className="relative flex items-center justify-between">
        <p className="text-xs font-medium uppercase tracking-[0.16em] text-muted-foreground">
          {label}
        </p>
        <Icon className={cn("size-4 transition-transform duration-300 group-hover:scale-125", toneRing[tone])} />
      </div>
      <div className="relative mt-4 flex items-end gap-2">
        <span className="font-display text-3xl font-semibold tabular-nums sm:text-4xl">{value}</span>
        {unit ? <span className="pb-1 text-sm text-muted-foreground">{unit}</span> : null}
      </div>
      <div className="relative mt-3 flex items-center gap-2 text-xs">
        {delta !== undefined ? (
          <span
            className={cn(
              "inline-flex items-center gap-1 rounded-full px-2 py-0.5 font-semibold",
              good ? "bg-neon/12 text-neon" : "bg-rose/15 text-rose",
            )}
          >
            {up ? <ArrowUpRight className="size-3" /> : <ArrowDownRight className="size-3" />}
            {Math.abs(delta)}%
          </span>
        ) : null}
        <span className="text-muted-foreground">{deltaLabel ?? hint}</span>
      </div>
    </article>
  );
}
