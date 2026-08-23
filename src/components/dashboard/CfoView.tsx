import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Coins, Megaphone, Target, Users, TrendingUp } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { MetricCard, Panel, Reveal } from "./primitives";
import { chartTooltip } from "./chart-theme";
import type { DashboardData } from "@/lib/dashboard-data";

const PRODUCT_COLORS = [
  "var(--neon)",
  "var(--cyan)",
  "var(--violet)",
  "var(--amber)",
];

export function CfoView({ data }: { data: DashboardData["cfo"] }) {
  return (
    <div className="space-y-5">
      {/* ── Metric Cards ── */}
      <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-4">
        <Reveal delay={0}>
          <MetricCard
            label="Avg Unit Cost"
            value={data.avgUnitCost}
            delta={data.avgUnitCostDelta}
            invertDelta
            deltaLabel="blended across products"
            icon={Coins}
            tone="amber"
          />
        </Reveal>
        <Reveal delay={70}>
          <MetricCard
            label="Total Ad Spend"
            value={data.adSpend}
            delta={data.adSpendDelta}
            deltaLabel="all paid channels"
            icon={Megaphone}
            tone="violet"
          />
        </Reveal>
        <Reveal delay={140}>
          <MetricCard
            label="Sales / Ad Spend (ROAS)"
            value={`${data.roas}x`}
            delta={6.4}
            deltaLabel="revenue ÷ ad spend"
            icon={Target}
            tone="neon"
          />
        </Reveal>
        <Reveal delay={210}>
          <MetricCard
            label="User Base Growth"
            value={data.userBase}
            unit="buyers"
            delta={data.userGrowth}
            deltaLabel="new buyers this period"
            icon={Users}
            tone="cyan"
          />
        </Reveal>
      </div>

      {/* ── Unit Cost per product ── */}
      <Reveal delay={240}>
        <Panel
          title="Unit Cost by product"
          subtitle="Average landed cost per unit — sourced from CSV Unit Cost column"
          action={<Badge className="bg-amber/15 text-amber">Varies ±5% day-to-day</Badge>}
        >
          <div className="h-[240px]">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.unitCostByProduct} barSize={40}>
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
                  tickFormatter={(v: number) => `₹${v.toFixed(0)}`}
                />
                <Tooltip
                  {...chartTooltip}
                  cursor={{ fill: "var(--surface-2)", opacity: 0.5 }}
                  formatter={(v: number, name: string) => [
                    `₹${v.toFixed(2)}`,
                    name === "cost" ? "Unit Cost" : "Selling Price",
                  ]}
                />
                <Legend wrapperStyle={{ fontSize: 12, paddingTop: 8 }} />
                <Bar dataKey="cost" name="Unit Cost" radius={[6, 6, 2, 2]} animationDuration={900}>
                  {data.unitCostByProduct.map((_, i) => (
                    <Cell key={i} fill={PRODUCT_COLORS[i % PRODUCT_COLORS.length]} />
                  ))}
                </Bar>
                <Bar dataKey="price" name="Selling Price" radius={[6, 6, 2, 2]} fill="var(--border)" animationDuration={1100} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Panel>
      </Reveal>

      {/* ── Revenue Growth + Ad Spend ── */}
      <Reveal delay={290}>
        <Panel
          title="Revenue Growth trendline"
          subtitle="Month-over-month actual revenue vs target"
          action={<Badge className="bg-neon/15 text-neon">Plan attainment 103%</Badge>}
        >
          <div className="h-[300px]">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data.monthly}>
                <defs>
                  <linearGradient id="rev" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="var(--neon)" stopOpacity={0.45} />
                    <stop offset="100%" stopColor="var(--neon)" stopOpacity={0} />
                  </linearGradient>
                </defs>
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
                  tickFormatter={(v: number) => `₹${(v / 100_000).toFixed(0)}L`}
                />
                <Tooltip
                  {...chartTooltip}
                  formatter={(v: number) => `₹${(v / 100_000).toFixed(2)}L`}
                />
                <Legend wrapperStyle={{ fontSize: 12, paddingTop: 8 }} />
                <Area
                  type="monotone"
                  dataKey="revenue"
                  name="Revenue"
                  stroke="var(--neon)"
                  strokeWidth={3}
                  fill="url(#rev)"
                  animationDuration={1200}
                />
                <Line
                  type="monotone"
                  dataKey="target"
                  name="Target"
                  stroke="var(--violet)"
                  strokeWidth={2}
                  strokeDasharray="5 4"
                  dot={false}
                  animationDuration={1400}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </Panel>
      </Reveal>

      {/* ── Ad Spend vs Sales + User Base Growth ── */}
      <div className="grid gap-5 lg:grid-cols-2">
        <Reveal delay={340}>
          <Panel
            title="Ad Spend vs Sales"
            subtitle="By product category — current filter period"
            className="h-full"
          >
            <div className="h-[280px]">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.adVsSales} barGap={4}>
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
                    tickFormatter={(v: number) => `₹${(v / 100_000).toFixed(1)}L`}
                  />
                  <Tooltip
                    {...chartTooltip}
                    cursor={{ fill: "var(--surface-2)", opacity: 0.5 }}
                    formatter={(v: number) => `₹${(v / 100_000).toFixed(2)}L`}
                  />
                  <Legend wrapperStyle={{ fontSize: 12, paddingTop: 8 }} />
                  <Bar
                    dataKey="adSpend"
                    name="Ad Spend"
                    fill="var(--violet)"
                    radius={[6, 6, 2, 2]}
                    animationDuration={900}
                  />
                  <Bar
                    dataKey="sales"
                    name="Sales"
                    fill="var(--neon)"
                    radius={[6, 6, 2, 2]}
                    animationDuration={1200}
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </Panel>
        </Reveal>

        <Reveal delay={380}>
          <Panel
            title="User Base Growth"
            subtitle="Monthly new buyer acquisitions across all cities"
            action={
              <Badge className="gap-1 bg-cyan/15 text-cyan">
                <TrendingUp className="size-3" /> +{data.userGrowth}% growth
              </Badge>
            }
            className="h-full"
          >
            <div className="h-[280px]">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={data.monthly}>
                  <defs>
                    <linearGradient id="ug" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="var(--cyan)" stopOpacity={0.45} />
                      <stop offset="100%" stopColor="var(--cyan)" stopOpacity={0} />
                    </linearGradient>
                  </defs>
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
                    tickFormatter={(v: number) => `${(v / 1000).toFixed(0)}k`}
                  />
                  <Tooltip
                    {...chartTooltip}
                    formatter={(v: number) => `${v.toLocaleString()} buyers`}
                  />
                  <Area
                    type="monotone"
                    dataKey="users"
                    name="New buyers"
                    stroke="var(--cyan)"
                    strokeWidth={2.5}
                    fill="url(#ug)"
                    animationDuration={1100}
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </Panel>
        </Reveal>
      </div>
    </div>
  );
}
