import {
  Area,
  AreaChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  Bar,
  BarChart,
  Cell,
} from "recharts";
import { CalendarX, PackageX, RefreshCcw, ShieldAlert, TrendingDown } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { MetricCard, Panel, Reveal } from "./primitives";
import { chartTooltip } from "./chart-theme";
import type { DashboardData } from "@/lib/dashboard-data";

const PRODUCT_COLORS = [
  "var(--neon)",
  "var(--cyan)",
  "var(--violet)",
  "var(--amber)",
];

export function CooView({ data }: { data: DashboardData["coo"] }) {
  return (
    <div className="space-y-5">
      {/* ── Metric Cards ── */}
      <div className="grid gap-5 md:grid-cols-3">
        <Reveal delay={0}>
          <MetricCard
            label="Stockout Days"
            value={data.stockoutDays}
            unit="days"
            delta={data.stockoutDelta}
            invertDelta
            deltaLabel="across all SKUs this period"
            icon={CalendarX}
            tone="rose"
          />
        </Reveal>
        <Reveal delay={80}>
          <MetricCard
            label="Warning Stocks"
            value={data.warningCount}
            unit="SKUs"
            hint="below safety cover threshold"
            icon={ShieldAlert}
            tone="amber"
          />
        </Reveal>
        <Reveal delay={160}>
          <MetricCard
            label="Returns & Cancellations"
            value={`${data.returnsRate}%`}
            delta={-1.1}
            invertDelta
            deltaLabel={`${data.returnsUnits} units reversed · ${data.returnsCost}`}
            icon={RefreshCcw}
            tone="cyan"
          />
        </Reveal>
      </div>

      {/* ── Inventory Forecast ── */}
      <Reveal delay={200}>
        <Panel
          title="Inventory Forecast"
          subtitle="On-hand cover vs 14-day projection against safety stock threshold"
          action={<Badge className="bg-cyan/15 text-cyan">Replenishment model v3</Badge>}
        >
          <div className="h-[320px]">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data.forecast}>
                <defs>
                  <linearGradient id="onHand" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="var(--cyan)" stopOpacity={0.5} />
                    <stop offset="100%" stopColor="var(--cyan)" stopOpacity={0} />
                  </linearGradient>
                  <linearGradient id="fc" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="var(--neon)" stopOpacity={0.35} />
                    <stop offset="100%" stopColor="var(--neon)" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid stroke="var(--border)" vertical={false} />
                <XAxis
                  dataKey="day"
                  stroke="var(--muted-foreground)"
                  fontSize={11}
                  tickLine={false}
                  axisLine={false}
                />
                <YAxis
                  stroke="var(--muted-foreground)"
                  fontSize={11}
                  tickLine={false}
                  axisLine={false}
                  tickFormatter={(v: number) => `${Math.round(v / 1000)}k`}
                />
                <Tooltip {...chartTooltip} formatter={(v: number) => v ? `${v.toLocaleString()} units` : "—"} />
                <Legend wrapperStyle={{ fontSize: 12, paddingTop: 8 }} />
                <ReferenceLine
                  y={data.forecast[0]?.safety}
                  stroke="var(--rose)"
                  strokeDasharray="4 4"
                  label={{
                    value: "Safety stock",
                    fill: "var(--rose)",
                    fontSize: 11,
                    position: "insideTopRight",
                  }}
                />
                <Area
                  type="monotone"
                  dataKey="onHand"
                  name="On hand"
                  stroke="var(--cyan)"
                  strokeWidth={2.5}
                  fill="url(#onHand)"
                  animationDuration={1100}
                  connectNulls
                />
                <Area
                  type="monotone"
                  dataKey="forecast"
                  name="Forecast"
                  stroke="var(--neon)"
                  strokeWidth={2.5}
                  strokeDasharray="5 4"
                  fill="url(#fc)"
                  animationDuration={1400}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </Panel>
      </Reveal>

      {/* ── Demand Growth by Category + Warning Stocks ── */}
      <div className="grid gap-5 lg:grid-cols-5">
        <Reveal delay={260} className="lg:col-span-3">
          <Panel
            title="Demand Growth by category"
            subtitle="Month-over-month % growth — Biscuits · Snacks · Beverages · Convenience"
            className="h-full"
          >
            <div className="h-[300px]">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={data.demandByCategory}>
                  <CartesianGrid stroke="var(--border)" vertical={false} />
                  <XAxis
                    dataKey="month"
                    stroke="var(--muted-foreground)"
                    fontSize={11}
                    tickLine={false}
                    axisLine={false}
                  />
                  <YAxis
                    stroke="var(--muted-foreground)"
                    fontSize={11}
                    tickLine={false}
                    axisLine={false}
                    unit="%"
                  />
                  <Tooltip {...chartTooltip} formatter={(v: number) => `${v}%`} />
                  <Legend wrapperStyle={{ fontSize: 12, paddingTop: 8 }} />
                  {(
                    [
                      ["Biscuits",          "var(--neon)"],
                      ["Snacks",            "var(--cyan)"],
                      ["Beverages",         "var(--violet)"],
                      ["Convenience Food",  "var(--amber)"],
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

        <Reveal delay={320} className="lg:col-span-2">
          <Panel
            title="Warning Stock alerts"
            subtitle="Days of cover remaining per SKU"
            className="h-full"
          >
            <ul className="space-y-3">
              {data.warningStocks.map((s) => (
                <li
                  key={s.sku}
                  className="rounded-xl border border-border bg-surface-2/50 p-3 transition-colors hover:border-amber/40"
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="min-w-0">
                      <p className="truncate text-sm font-semibold">{s.name}</p>
                      <p className="text-xs text-muted-foreground">
                        {s.sku} · {s.location}
                      </p>
                    </div>
                    <Badge
                      className={
                        s.cover < 1.5
                          ? "bg-rose/15 text-rose shrink-0"
                          : "bg-amber/15 text-amber shrink-0"
                      }
                    >
                      {s.cover}d
                    </Badge>
                  </div>
                  <Progress
                    value={Math.min(100, s.cover * 25)}
                    className="mt-2 h-1.5"
                  />
                </li>
              ))}
              <li className="flex items-center gap-2 text-xs text-muted-foreground pt-1">
                <PackageX className="size-3 text-rose" />
                Under 1.5 days triggers emergency replenishment PO.
              </li>
            </ul>
          </Panel>
        </Reveal>
      </div>

      {/* ── Returns & Cancellations by Product ── */}
      <Reveal delay={380}>
        <Panel
          title="Returns & Cancellations breakdown"
          subtitle="Units returned and cost per product line (1–8% return rate per CSV data)"
          action={
            <Badge className="gap-1 bg-rose/15 text-rose">
              <TrendingDown className="size-3" /> {data.returnsUnits} units reversed
            </Badge>
          }
        >
          <div className="h-[260px]">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.returnsByProduct} barGap={6}>
                <CartesianGrid stroke="var(--border)" vertical={false} />
                <XAxis
                  dataKey="name"
                  stroke="var(--muted-foreground)"
                  fontSize={11}
                  tickLine={false}
                  axisLine={false}
                />
                <YAxis
                  stroke="var(--muted-foreground)"
                  fontSize={11}
                  tickLine={false}
                  axisLine={false}
                />
                <Tooltip
                  {...chartTooltip}
                  cursor={{ fill: "var(--surface-2)", opacity: 0.5 }}
                />
                <Legend wrapperStyle={{ fontSize: 12, paddingTop: 8 }} />
                <Bar dataKey="returns" name="Units returned" radius={[6, 6, 2, 2]} animationDuration={900}>
                  {data.returnsByProduct.map((_, i) => (
                    <Cell key={i} fill={PRODUCT_COLORS[i % PRODUCT_COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Panel>
      </Reveal>
    </div>
  );
}
