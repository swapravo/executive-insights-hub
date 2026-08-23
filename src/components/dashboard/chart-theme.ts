export const chartTooltip = {
  contentStyle: {
    background: "color-mix(in oklab, var(--surface) 92%, transparent)",
    border: "1px solid var(--border)",
    borderRadius: "12px",
    boxShadow: "0 18px 40px -20px rgba(0,0,0,.8)",
    fontSize: 12,
    color: "var(--foreground)",
    backdropFilter: "blur(12px)",
  },
  labelStyle: { color: "var(--muted-foreground)", marginBottom: 4 },
  itemStyle: { color: "var(--foreground)" },
} as const;
