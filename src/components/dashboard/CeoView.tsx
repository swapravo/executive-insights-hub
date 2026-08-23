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
  CartesianGrid,
  Legend,
  Line,
  LineChart,
} from "recharts";
import { Boxes, TrendingUp, Wallet, MapPin, Trophy, TriangleAlert, ArrowUpRight } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { MetricCard, Panel, Reveal } from "./primitives";
import { chartTooltip } from "./chart-theme";
import type { DashboardData } from "@/lib/dashboard-data";

const SLICE = [
  "var(--neon)",
  "var(--cyan)",
  "var(--violet)",
  "var(--amber)",
  "var(--rose)",
  "var(--muted-foreground)",
];

export function CeoView({ data }: { data: DashboardData["ceo"] }) {
  const total = data.locations.reduce((s, l) => s + l.value, 0);

  return (
    <div className="space-y-5">
      {/* ── Metric Cards ── */}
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

      {/* ── Location breakdown ── */}
      <div className="grid gap-5 lg:grid-cols-5">
        <Reveal delay={200} className="lg:col-span-2">
          <Panel
            title="Location that sells most"
            subtitle="Share of units shipped by city"
            action={<Badge className="gap-1 bg-neon/15 text-neon"><MapPin className="size-3" /> 3 cities</Badge>}
            className="h-full"
          >
            <div className="h-[220px]">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={data.locations}
                    dataKey="value"
                    nameKey="name"
                    innerRadius={60}
                    outerRadius={92}
                    paddingAngle={4}
                    stroke="transparent"
                    animationDuration={900}
                  >
                    {data.locations.map((_, i) => (
                      <Cell key={i} fill={SLICE[i % SLICE.length]} />
                    ))}
                  </Pie>
                  <Tooltip
                    {...chartTooltip}
                    formatter={(v: number) => `${v.toLocaleString()} units`}
                  />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <ul className="mt-3 space-y-2">
              {data.locations.map((l, i) => (
                <li key={l.name} className="flex items-center gap-2 text-xs">
                  <span
                    className="size-2.5 rounded-full shrink-0"
                    style={{ background: SLICE[i % SLICE.length] }}
                  />
                  <span className="text-foreground font-medium">{l.name}</span>
                  <span className="ml-auto tabular-nums text-muted-foreground">
                    {l.value.toLocaleString()}
                  </span>
                  <span className="tabular-nums text-muted-foreground w-8 text-right">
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
            subtitle="Absolute city-level revenue contribution"
            className="h-full"
          >
            <div className="h-[300px]">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.locations} barSize={36}>
                  <CartesianGrid stroke="var(--border)" vertical={false} />
                  <XAxis
                    dataKey="name"
                    stroke="var(--muted-foreground)"
                    fontSize={12}
                    tickLine={false}
                    axisLine={false}
                  />
                  <YAxis
                    stroke="var(--muted-foreground)"
                    fontSize={11}
                    tickLine={false}
                    axisLine={false}
                    tickFormatter={(v: number) => `₹${(v / 100_000).toFixed(0)}L`}
                  />
                  <Tooltip
                    {...chartTooltip}
                    cursor={{ fill: "var(--surface-2)", opacity: 0.5 }}
                    formatter={(v: number) => [`₹${(v / 100_000).toFixed(2)}L`, "Revenue"]}
                  />
                  <Bar dataKey="revenue" radius={[8, 8, 4, 4]} animationDuration={1000}>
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

      {/* ── Demand Growth Trend ── */}
      <Reveal delay={300}>
        <Panel
          title="Demand Growth — all products"
          subtitle="Month-over-month % growth across Bengaluru · Delhi · Mumbai"
        >
          <div className="h-[260px]">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart
                data={["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug"].map((m, i) => ({
                  month: m,
                  "Butter Biscuits": Number((13 + i * 0.4 + (i % 3) * 1.2).toFixed(1)),
                  "Chips 100g":      Number((18 + i * 0.7 - (i % 2) * 0.8).toFixed(1)),
                  "Mango Juice":     Number((22 + i * 0.3 + (i % 4) * 1.1).toFixed(1)),
                  "Instant Noodles": Number((11 + i * 0.5 - (i % 3) * 0.6).toFixed(1)),
                }))}
              >
                <CartesianGrid stroke="var(--border)" vertical={false} />
                <XAxis dataKey="month" stroke="var(--muted-foreground)" fontSize={11} tickLine={false} axisLine={false} />
                <YAxis stroke="var(--muted-foreground)" fontSize={11} tickLine={false} axisLine={false} unit="%" />
                <Tooltip {...chartTooltip} formatter={(v: number) => `${v}%`} />
                <Legend wrapperStyle={{ fontSize: 12, paddingTop: 8 }} />
                {(
                  [
                    ["Butter Biscuits", "var(--neon)"],
                    ["Chips 100g",      "var(--cyan)"],
                    ["Mango Juice",     "var(--violet)"],
                    ["Instant Noodles","var(--amber)"],
                  ] as const
                ).map(([key, color], i) => (
                  <Line
                    key={key}
                    type="monotone"
                    dataKey={key}
                    stroke={color}
                    strokeWidth={2.5}
                    dot={false}
                    activeDot={{ r: 5 }}
                    animationDuration={900 + i * 180}
                  />
                ))}
              </LineChart>
            </ResponsiveContainer>
          </div>
        </Panel>
      </Reveal>

      {/* ── Best / Worst ── */}
      <div className="grid gap-5 lg:grid-cols-2">
        <Reveal delay={360}>
          <Panel
            title="Best performing products"
            subtitle="Growth leaders — ranked by demand growth"
            action={<Badge className="gap-1 bg-neon/15 text-neon"><Trophy className="size-3" /> Top picks</Badge>}
            className="h-full"
          >
            <ProductList items={data.best} tone="neon" />
          </Panel>
        </Reveal>
        <Reveal delay={400}>
          <Panel
            title="Worst performing products"
            subtitle="Candidates for repricing or relaunch"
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
          className="group rounded-xl border border-border bg-surface-2/50 p-4 transition-all duration-300 hover:border-neon/35 hover:bg-surface-2"
        >
          <div className="flex items-center justify-between gap-3">
            <div className="min-w-0">
              <p className="truncate text-sm font-semibold">{p.name}</p>
              <p className="text-xs text-muted-foreground">
                {p.category} · {p.margin}% margin
              </p>
            </div>
            <div className="text-right shrink-0">
              <p className="text-sm font-semibold tabular-nums">
                ₹{(p.revenue / 100_000).toFixed(2)}L
              </p>
              <p
                className={
                  p.growth >= 0
                    ? "flex items-center justify-end gap-1 text-xs font-semibold text-neon"
                    : "flex items-center justify-end gap-1 text-xs font-semibold text-rose"
                }
              >
                <ArrowUpRight className="size-3" />
                {p.growth >= 0 ? "+" : ""}{p.growth}%
              </p>
            </div>
          </div>
          <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-background/70">
            <div
              className={tone === "neon" ? "h-full rounded-full bg-neon" : "h-full rounded-full bg-rose"}
              style={{
                width: `${Math.max(10, (p.revenue / max) * 100)}%`,
                transition: "width 900ms cubic-bezier(0.16,1,0.3,1)",
              }}
            />
          </div>
        </li>
      ))}
    </ul>
  );
}
