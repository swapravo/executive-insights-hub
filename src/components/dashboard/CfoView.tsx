import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Coins, Megaphone, Target, Users } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { MetricCard, Panel, Reveal } from "./primitives";
import { chartTooltip } from "./chart-theme";
import type { DashboardData } from "@/lib/dashboard-data";

export function CfoView({ data }: { data: DashboardData["cfo"] }) {
  return (
    <div className="space-y-5">
      <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-4">
        <Reveal delay={0}>
          <MetricCard
            label="Average Unit Cost"
            value={data.avgUnitCost}
            delta={data.avgUnitCostDelta}
            invertDelta
            deltaLabel="landed cost per unit"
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
            label="Return on Ad Spend"
            value={`${data.roas}x`}
            delta={6.4}
            deltaLabel="sales ÷ ad spend"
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
            deltaLabel="active in period"
            icon={Users}
            tone="cyan"
          />
        </Reveal>
      </div>

      <Reveal delay={250}>
        <Panel
          title="Revenue growth trendline"
          subtitle="Month-over-month revenue against plan"
          action={<Badge className="bg-neon/15 text-neon">Plan attainment 103%</Badge>}
        >
          <div className="h-[330px]">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data.monthly}>
                <defs>
                  <linearGradient id="rev" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="var(--neon)" stopOpacity={0.45} />
                    <stop offset="100%" stopColor="var(--neon)" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid stroke="var(--border)" vertical={false} />
                <XAxis dataKey="month" stroke="var(--muted-foreground)" fontSize={11} tickLine={false} axisLine={false} />
                <YAxis
                  stroke="var(--muted-foreground)"
                  fontSize={11}
                  tickLine={false}
                  axisLine={false}
                  tickFormatter={(v: number) => `₹${(v / 10_000_000).toFixed(1)}Cr`}
                />
                <Tooltip
                  {...chartTooltip}
                  formatter={(v: number) => `₹${(v / 10_000_000).toFixed(2)}Cr`}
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

      <div className="grid gap-5 lg:grid-cols-2">
        <Reveal delay={300}>
          <Panel title="Ad Spend vs Sales" subtitle="By category, current period" className="h-full">
            <div className="h-[300px]">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.adVsSales} barGap={4}>
                  <CartesianGrid stroke="var(--border)" vertical={false} />
                  <XAxis dataKey="name" stroke="var(--muted-foreground)" fontSize={11} tickLine={false} axisLine={false} />
                  <YAxis
                    stroke="var(--muted-foreground)"
                    fontSize={11}
                    tickLine={false}
                    axisLine={false}
                    tickFormatter={(v: number) => `₹${(v / 10_000_000).toFixed(1)}Cr`}
                  />
                  <Tooltip
                    {...chartTooltip}
                    cursor={{ fill: "var(--surface-2)", opacity: 0.5 }}
                    formatter={(v: number) => `₹${(v / 10_000_000).toFixed(2)}Cr`}
                  />
                  <Legend wrapperStyle={{ fontSize: 12, paddingTop: 8 }} />
                  <Bar dataKey="adSpend" name="Ad spend" fill="var(--violet)" radius={[6, 6, 2, 2]} animationDuration={900} />
                  <Bar dataKey="sales" name="Sales" fill="var(--neon)" radius={[6, 6, 2, 2]} animationDuration={1200} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </Panel>
        </Reveal>

        <Reveal delay={340}>
          <Panel title="Efficiency ledger" subtitle="Monthly ROAS and buyer acquisition" className="h-full">
            <div className="max-h-[300px] overflow-y-auto pr-1">
              <table className="w-full text-sm">
                <thead className="sticky top-0 bg-surface/95 text-left text-xs uppercase tracking-[0.12em] text-muted-foreground backdrop-blur">
                  <tr>
                    <th className="py-2 font-medium">Month</th>
                    <th className="py-2 text-right font-medium">Ad spend</th>
                    <th className="py-2 text-right font-medium">Sales</th>
                    <th className="py-2 text-right font-medium">ROAS</th>
                  </tr>
                </thead>
                <tbody>
                  {data.monthly.map((m) => {
                    const roas = m.sales / m.adSpend;
                    return (
                      <tr key={m.month} className="border-t border-border transition-colors hover:bg-surface-2/70">
                        <td className="py-2.5 font-medium">{m.month}</td>
                        <td className="py-2.5 text-right tabular-nums text-muted-foreground">
                          ₹{(m.adSpend / 100000).toFixed(1)}L
                        </td>
                        <td className="py-2.5 text-right tabular-nums">
                          ₹{(m.sales / 10_000_000).toFixed(2)}Cr
                        </td>
                        <td className="py-2.5 text-right">
                          <span
                            className={
                              roas >= 11
                                ? "rounded-full bg-neon/15 px-2 py-0.5 text-xs font-semibold tabular-nums text-neon"
                                : "rounded-full bg-amber/15 px-2 py-0.5 text-xs font-semibold tabular-nums text-amber"
                            }
                          >
                            {roas.toFixed(1)}x
                          </span>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </Panel>
        </Reveal>
      </div>
    </div>
  );
}
