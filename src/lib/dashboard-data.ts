export type Filters = {
  range: string;
  location: string;
  category: string;
};

export const RANGES = ["Last 7 days", "Last 30 days", "This Quarter", "YTD"] as const;
export const LOCATIONS = [
  "All Locations",
  "Mumbai",
  "Delhi NCR",
  "Bengaluru",
  "Kolkata",
  "Chennai",
] as const;
export const CATEGORIES = [
  "All Categories",
  "Snacks",
  "Beverages",
  "Dairy",
  "Bakery",
  "Frozen",
] as const;

export const DEFAULT_FILTERS: Filters = {
  range: "Last 30 days",
  location: "All Locations",
  category: "All Categories",
};

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

/** Deterministic pseudo-random so "filtered" data feels real but never jumps around. */
function hash(seed: string) {
  let h = 2166136261;
  for (let i = 0; i < seed.length; i += 1) {
    h ^= seed.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return () => {
    h = Math.imul(h ^ (h >>> 15), 2246822507);
    h ^= h >>> 13;
    return ((h >>> 0) % 10000) / 10000;
  };
}

function factor(f: Filters) {
  const rand = hash(`${f.range}|${f.location}|${f.category}`);
  const scale =
    (f.location === "All Locations" ? 1 : 0.22 + rand() * 0.18) *
    (f.category === "All Categories" ? 1 : 0.28 + rand() * 0.2) *
    ({ "Last 7 days": 0.26, "Last 30 days": 1, "This Quarter": 2.7, YTD: 9.4 }[f.range] ?? 1);
  return { rand, scale };
}

const money = (n: number) =>
  n >= 1_000_000_0
    ? `₹${(n / 10_000_000).toFixed(2)}Cr`
    : n >= 100000
      ? `₹${(n / 100000).toFixed(2)}L`
      : `₹${Math.round(n).toLocaleString("en-IN")}`;

const compact = (n: number) =>
  n >= 1_000_000 ? `${(n / 1_000_000).toFixed(2)}M` : `${Math.round(n).toLocaleString("en-IN")}`;

export function buildData(f: Filters) {
  const { rand, scale } = factor(f);
  const jitter = (base: number, spread = 0.14) => base * (1 - spread / 2 + rand() * spread);

  const unitsSold = jitter(1_845_000) * scale;
  const revenue = jitter(268_000_000) * scale;
  const adSpend = jitter(21_400_000) * scale;
  const demandGrowth = jitter(14.6);

  const locations = ["Mumbai", "Delhi NCR", "Bengaluru", "Kolkata", "Chennai", "Pune"].map(
    (name) => ({
      name,
      value: Math.round(jitter(1) * 100000 * scale * (name === f.location ? 2.1 : 1)),
    }),
  );

  const products = [
    "Crunch Masala Chips",
    "Cold Brew Nitro Can",
    "Farmhouse Greek Yogurt",
    "Sourdough Multigrain",
    "Choco Hazelnut Spread",
    "Frozen Paratha Family Pack",
    "Sparkling Lime Zero",
    "Herbal Green Tea 100s",
  ].map((name, i) => {
    const growth = jitter(28 - i * 7.4, 0.5);
    return {
      name,
      category: CATEGORIES[1 + (i % 5)] as string,
      revenue: Math.round(jitter(38_000_000 - i * 3_600_000) * scale),
      growth: Number(growth.toFixed(1)),
      margin: Number(jitter(34 - i * 2.1).toFixed(1)),
    };
  });

  const monthly = MONTHS.slice(0, 12).map((m, i) => {
    const base = jitter(18_500_000 + i * 1_450_000, 0.1) * (scale / 9.4 || 1);
    const spend = base * jitter(0.085, 0.2);
    return {
      month: m,
      revenue: Math.round(base),
      target: Math.round(base * jitter(1.04, 0.06)),
      adSpend: Math.round(spend),
      sales: Math.round(base * jitter(1.02, 0.08)),
      users: Math.round(jitter(120_000 + i * 14_500, 0.08)),
    };
  });

  const forecast = Array.from({ length: 14 }, (_, i) => {
    const day = `D${i + 1}`;
    const stock = jitter(92_000 - i * 3_200, 0.08) * (scale > 2 ? 2 : 1);
    return {
      day,
      onHand: i <= 8 ? Math.round(stock) : null,
      forecast: Math.round(stock * jitter(0.99, 0.05)),
      safety: Math.round(38_000 * (scale > 2 ? 2 : 1)),
    };
  });

  const demandByCategory = MONTHS.slice(0, 8).map((m) => ({
    month: m,
    Snacks: Number(jitter(16, 0.6).toFixed(1)),
    Beverages: Number(jitter(21, 0.6).toFixed(1)),
    Dairy: Number(jitter(11, 0.7).toFixed(1)),
    Frozen: Number(jitter(7, 0.9).toFixed(1)),
  }));

  const adVsSales = ["Snacks", "Beverages", "Dairy", "Bakery", "Frozen", "Confectionery"].map(
    (name) => {
      const spend = Math.round(jitter(3_400_000) * (scale / 3 || 1));
      return { name, adSpend: spend, sales: Math.round(spend * jitter(4.6, 0.5)) };
    },
  );

  const warningStocks = [
    { sku: "SNK-1042", name: "Crunch Masala Chips 90g", location: "Mumbai", cover: 1.4 },
    { sku: "BEV-2210", name: "Cold Brew Nitro Can", location: "Bengaluru", cover: 2.1 },
    { sku: "DRY-3391", name: "Greek Yogurt 400g", location: "Delhi NCR", cover: 0.8 },
    { sku: "FRZ-8120", name: "Frozen Paratha 10s", location: "Kolkata", cover: 2.9 },
    { sku: "BAK-5567", name: "Sourdough Multigrain", location: "Chennai", cover: 1.9 },
  ];

  const sorted = [...products].sort((a, b) => b.growth - a.growth);

  return {
    ceo: {
      unitsSold: compact(unitsSold),
      unitsSoldDelta: Number(jitter(9.4, 0.8).toFixed(1)),
      revenue: money(revenue),
      revenueDelta: Number(jitter(12.8, 0.6).toFixed(1)),
      demandGrowth: Number(demandGrowth.toFixed(1)),
      demandDelta: Number(jitter(3.1, 1).toFixed(1)),
      locations,
      best: sorted.slice(0, 4),
      worst: sorted.slice(-3).reverse(),
    },
    coo: {
      stockoutDays: Math.round(jitter(6, 0.9)),
      stockoutDelta: Number(jitter(-18, 0.5).toFixed(1)),
      warningCount: warningStocks.length + Math.round(jitter(9, 0.9)),
      returnsRate: Number(jitter(2.4, 0.5).toFixed(2)),
      returnsUnits: compact(jitter(24_000) * scale),
      forecast,
      demandByCategory,
      warningStocks,
    },
    cfo: {
      avgUnitCost: `₹${jitter(42.6, 0.2).toFixed(2)}`,
      avgUnitCostDelta: Number(jitter(-2.6, 0.8).toFixed(1)),
      adSpend: money(adSpend),
      adSpendDelta: Number(jitter(8.2, 0.7).toFixed(1)),
      roas: Number((revenue / adSpend).toFixed(2)),
      userBase: compact(jitter(1_420_000)),
      userGrowth: Number(jitter(17.5, 0.5).toFixed(1)),
      monthly,
      adVsSales,
    },
  };
}

export type DashboardData = ReturnType<typeof buildData>;
