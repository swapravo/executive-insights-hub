import {
  Bar,
  BarChart,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Boxes, Flame, TrendingUp, Trophy, TriangleAlert, Wallet } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { MetricCard, Panel, Reveal } from "./primitives";
import { chartTooltip } from "./chart-theme";
import type { DashboardData } from "@/lib/dashboard-data";

const SLICE = ["var(--neon)", "var(--cyan)", "var(--violet)", "var(--amber)", "var(--rose)", "var(--muted-foreground)"];

export function CeoView({ data }: { data: DashboardData["ceo"] }) {
  const total = data.locations.reduce((s, l) => s + l.value, 0);

  return (
    <div className="space-y-5">
      <div className="grid gap-5 md:grid-cols-3">
        <Reveal delay={0}>
          <MetricCard
            label="Total Inventory Sold"
            value={data.unitsSold}
            unit="units"
            delta={data.unitsSoldDelta}
            deltaLabel="vs previous period"
            icon={Boxes}
            tone="neon"
          />
        </Reveal>
        <Reveal delay={80}>
          <MetricCard
            label="Total Incoming Revenue"
            value={data.revenue}
            delta={data.revenueDelta}
            deltaLabel="net of trade spend"
            icon={Wallet}
            tone="cyan"
          />
        </Reveal>
        <Reveal delay={160}>
          <MetricCard
            label="Overall Demand Growth"
            value={`${data.demandGrowth}%`}
            delta={data.demandDelta}
            deltaLabel="blended across channels"
            icon={TrendingUp}
            tone="violet"
          />
        </Reveal>
      </div>

      <div className="grid gap-5 lg:grid-cols-5">
        <Reveal delay={200} className="lg:col-span-2">
          <Panel
            title="Location that sells most"
            subtitle="Share of units shipped by metro cluster"
            className="h-full"
          >
            <div className="h-[240px]">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={data.locations}
                    dataKey="value"
                    nameKey="name"
                    innerRadius={62}
                    outerRadius={96}
                    paddingAngle={3}
                    stroke="transparent"
                    animationDuration={900}
                  >
                    {data.locations.map((_, i) => (
                      <Cell key={i} fill={SLICE[i % SLICE.length]} />
                    ))}
                  </Pie>
                  <Tooltip {...chartTooltip} formatter={(v: number) => `${v.toLocaleString()} units`} />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <ul className="mt-4 grid grid-cols-2 gap-2 text-xs">
              {data.locations.map((l, i) => (
                <li key={l.name} className="flex items-center gap-2 text-muted-foreground">
                  <span
                    className="size-2 rounded-full"
                    style={{ background: SLICE[i % SLICE.length] }}
                  />
                  <span className="text-foreground">{l.name}</span>
                  <span className="ml-auto tabular-nums">
                    {Math.round((l.value / total) * 100)}%
                  </span>
                </li>
              ))}
            </ul>
          </Panel>
        </Reveal>

        <Reveal delay={260} className="lg:col-span-3">
          <Panel
            title="Revenue by location"
            subtitle="Absolute contribution, current filter set"
            className="h-full"
          >
            <div className="h-[340px]">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.locations} barSize={26}>
                  <XAxis dataKey="name" stroke="var(--muted-foreground)" fontSize={11} tickLine={false} axisLine={false} />
                  <YAxis
                    stroke="var(--muted-foreground)"
                    fontSize={11}
                    tickLine={false}
                    axisLine={false}
                    tickFormatter={(v: number) => `${Math.round(v / 1000)}k`}
                  />
                  <Tooltip {...chartTooltip} cursor={{ fill: "var(--surface-2)", opacity: 0.5 }} />
                  <Bar dataKey="value" radius={[8, 8, 4, 4]} animationDuration={1000}>
                    {data.locations.map((_, i) => (
                      <Cell key={i} fill={SLICE[i % SLICE.length]} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </Panel>
        </Reveal>
      </div>

      <div className="grid gap-5 lg:grid-cols-2">
        <Reveal delay={300}>
          <Panel
            title="Best performing products"
            subtitle="Growth leaders driving the portfolio"
            action={<Badge className="gap-1 bg-neon/15 text-neon"><Trophy className="size-3" /> Top 4</Badge>}
            className="h-full"
          >
            <ProductList items={data.best} tone="neon" />
          </Panel>
        </Reveal>
        <Reveal delay={340}>
          <Panel
            title="Worst performing products"
            subtitle="Candidates for rationalisation or relaunch"
            action={<Badge className="gap-1 bg-rose/15 text-rose"><TriangleAlert className="size-3" /> Watchlist</Badge>}
            className="h-full"
          >
            <ProductList items={data.worst} tone="rose" />
          </Panel>
        </Reveal>
      </div>
    </div>
  );
}

function ProductList({
  items,
  tone,
}: {
  items: DashboardData["ceo"]["best"];
  tone: "neon" | "rose";
}) {
  const max = Math.max(...items.map((i) => i.revenue));
  return (
    <ul className="space-y-3">
      {items.map((p) => (
        <li
          key={p.name}
          className="group rounded-xl border border-border bg-surface-2/50 p-3 transition-all duration-300 hover:border-neon/35 hover:bg-surface-2"
        >
          <div className="flex items-center justify-between gap-3">
            <div className="min-w-0">
              <p className="truncate text-sm font-semibold">{p.name}</p>
              <p className="text-xs text-muted-foreground">
                {p.category} · {p.margin}% margin
              </p>
            </div>
            <div className="text-right">
              <p className="text-sm font-semibold tabular-nums">
                ₹{(p.revenue / 10_000_000).toFixed(2)}Cr
              </p>
              <p
                className={
                  p.growth >= 0
                    ? "text-xs font-semibold text-neon"
                    : "text-xs font-semibold text-rose"
                }
              >
                {p.growth >= 0 ? "+" : ""}
                {p.growth}%
              </p>
            </div>
          </div>
          <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-background/70">
            <div
              className={tone === "neon" ? "h-full rounded-full bg-neon" : "h-full rounded-full bg-rose"}
              style={{
                width: `${Math.max(8, (p.revenue / max) * 100)}%`,
                transition: "width 900ms cubic-bezier(0.16,1,0.3,1)",
              }}
            />
          </div>
        </li>
      ))}
      <li className="flex items-center gap-2 pt-1 text-xs text-muted-foreground">
        <Flame className="size-3 text-amber" />
        Ranked by demand growth within the selected filters.
      </li>
    </ul>
  );
}
