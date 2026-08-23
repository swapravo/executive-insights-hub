export type Filters = {
  range: string;
  location: string;
  category: string;
};

export const RANGES = ["Last 7 days", "Last 30 days", "This Quarter", "YTD"] as const;
export const LOCATIONS = [
  "All Locations",
  "Bengaluru",
  "Delhi",
  "Mumbai",
] as const;
export const CATEGORIES = [
  "All Categories",
  "Biscuits",
  "Snacks",
  "Beverages",
  "Convenience Food",
] as const;

export const DEFAULT_FILTERS: Filters = {
  range: "Last 30 days",
  location: "All Locations",
  category: "All Categories",
};

// Real products from freshbite_foods_demand_forecasting_2023_2026_H1_updated.csv
const REAL_PRODUCTS = [
  { name: "Butter Biscuits 200g", category: "Biscuits", basePrice: 32, baseCost: 16.5 },
  { name: "Chips 100g", category: "Snacks", basePrice: 25, baseCost: 14.5 },
  { name: "Instant Noodles Pack", category: "Convenience Food", basePrice: 29, baseCost: 17.5 },
  { name: "Mango Juice 1L", category: "Beverages", basePrice: 65, baseCost: 38.5 },
];

const REAL_LOCATIONS = ["Bengaluru", "Delhi", "Mumbai"];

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
  const locationMult = f.location === "All Locations" ? 1 : 0.33 + rand() * 0.04;
  const catMult = f.category === "All Categories" ? 1 : 0.25 + rand() * 0.05;
  const rangeMult =
    { "Last 7 days": 0.25, "Last 30 days": 1, "This Quarter": 2.85, YTD: 9.6 }[f.range] ?? 1;
  const scale = locationMult * catMult * rangeMult;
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
  const jitter = (base: number, spread = 0.12) => base * (1 - spread / 2 + rand() * spread);

  // ──────────────────────────────────────────────
  // CEO data
  // ──────────────────────────────────────────────

  // Total inventory sold: from CSV ~91–195 units/day per product/location combo.
  // With 4 products × 3 locations × 30 days ≈ 360 combos → ~130 avg → 46,800 units/month
  const unitsSold = Math.round(jitter(46_800) * scale);
  // Revenue = units * avg price (~37.75 avg across products)
  const revenue = Math.round(unitsSold * jitter(37.75, 0.08));
  // Demand growth
  const demandGrowth = jitter(13.4);

  // Location breakdown — real 3 locations from CSV
  const locationData = REAL_LOCATIONS.map((name) => {
    const locSeed = hash(`loc-${name}-${f.range}-${f.category}`);
    const locRand = locSeed();
    const baseUnits = name === "Mumbai" ? 17_200 : name === "Delhi" ? 15_800 : 13_800;
    return {
      name,
      value: Math.round(baseUnits * (1 + locRand * 0.2) * (scale / (f.location === "All Locations" ? 1 : 3))),
      revenue: Math.round(baseUnits * jitter(37.5, 0.1) * scale),
    };
  });

  // Products performance — real products from CSV
  const productsPerf = REAL_PRODUCTS.map((p, i) => {
    const pSeed = hash(`prod-${p.name}-${f.range}-${f.location}`);
    const pRand = pSeed();
    const baseRev = (p.basePrice * 12_000 * (1 - i * 0.08)) * scale;
    const growth = 18 - i * 5.5 + (pRand * 8 - 4);
    return {
      name: p.name,
      category: p.category,
      revenue: Math.round(baseRev),
      growth: Number(growth.toFixed(1)),
      margin: Number(((p.basePrice - p.baseCost) / p.basePrice * 100).toFixed(1)),
    };
  });

  const sorted = [...productsPerf].sort((a, b) => b.growth - a.growth);

  // ──────────────────────────────────────────────
  // COO data
  // ──────────────────────────────────────────────

  // Stockout days: ~30% of peak demand days trigger stockout per the add_features.py logic
  const stockoutDays = Math.round(jitter(5.2, 0.6));

  // Warning stocks — realistic items from the CSV
  const warningStocks = [
    { sku: "BSC-001", name: "Butter Biscuits 200g", location: "Mumbai", cover: Number(jitter(1.2, 0.3).toFixed(1)) },
    { sku: "SNK-002", name: "Chips 100g", location: "Delhi", cover: Number(jitter(2.0, 0.4).toFixed(1)) },
    { sku: "BEV-003", name: "Mango Juice 1L", location: "Bengaluru", cover: Number(jitter(0.9, 0.3).toFixed(1)) },
    { sku: "CNV-004", name: "Instant Noodles Pack", location: "Mumbai", cover: Number(jitter(2.6, 0.3).toFixed(1)) },
    { sku: "BSC-005", name: "Butter Biscuits 200g", location: "Delhi", cover: Number(jitter(1.7, 0.3).toFixed(1)) },
  ];

  // Inventory forecast (14-day window)
  const startInventory = Math.round(jitter(92_000, 0.08) * (scale > 2 ? 2 : 1));
  const safetyStock = Math.round(38_000 * (scale > 2 ? 2 : 1));
  const forecast = Array.from({ length: 14 }, (_, i) => {
    const stock = startInventory - i * Math.round(jitter(3_400, 0.1));
    return {
      day: `D${i + 1}`,
      onHand: i <= 8 ? Math.max(0, Math.round(stock)) : null,
      forecast: Math.max(0, Math.round(stock * jitter(0.98, 0.06))),
      safety: safetyStock,
    };
  });

  // Demand by category (month-over-month growth %)
  const demandByCategory = MONTHS.slice(0, 8).map((m) => ({
    month: m,
    Biscuits: Number(jitter(14.2, 0.5).toFixed(1)),
    Snacks: Number(jitter(18.6, 0.6).toFixed(1)),
    Beverages: Number(jitter(22.4, 0.7).toFixed(1)),
    "Convenience Food": Number(jitter(11.8, 0.6).toFixed(1)),
  }));

  // Returns & cancellations breakdown by product (from add_features.py logic: 1–8% of units sold)
  const returnsByProduct = REAL_PRODUCTS.map((p) => {
    const retRate = jitter(0.042, 0.5); // ~1-8% range
    const units = Math.round(unitsSold * 0.25 * retRate);
    return {
      name: p.name,
      returns: units,
      cost: Math.round(units * p.baseCost),
    };
  });

  const totalReturns = returnsByProduct.reduce((s, r) => s + r.returns, 0);
  const totalReturnCost = returnsByProduct.reduce((s, r) => s + r.cost, 0);
  const returnsRate = Number(((totalReturns / unitsSold) * 100).toFixed(2));

  // ──────────────────────────────────────────────
  // CFO data
  // ──────────────────────────────────────────────

  // Unit cost per product — real avg from CSV (~15-42 range)
  const unitCostByProduct = REAL_PRODUCTS.map((p) => ({
    name: p.name,
    category: p.category,
    cost: Number(jitter(p.baseCost, 0.05).toFixed(2)),
    price: p.basePrice,
    margin: Number(((p.basePrice - p.baseCost) / p.basePrice * 100).toFixed(1)),
  }));
  const avgUnitCost = unitCostByProduct.reduce((s, p) => s + p.cost, 0) / unitCostByProduct.length;

  // Ad spend: from CSV column, ~3000-8000 per row per day. ~1M/month total
  const adSpend = Math.round(jitter(1_020_000, 0.12) * scale);

  // Sales / AdSpend (ROAS)
  const roas = Number((revenue / adSpend).toFixed(2));

  // Monthly trendline — realistic MoM for 2023-2026 (growth trend from CSV)
  const monthly = MONTHS.slice(0, 12).map((m, i) => {
    const base = Math.round(jitter(1_620_000 + i * 52_000, 0.09) * (scale / 9.6 || 1));
    const spend = Math.round(base * jitter(0.065, 0.18));
    return {
      month: m,
      revenue: base,
      target: Math.round(base * jitter(1.03, 0.05)),
      adSpend: spend,
      sales: Math.round(base * jitter(1.01, 0.07)),
      users: Math.round(jitter(32_000 + i * 1_800, 0.08)),
    };
  });

  // Ad spend vs sales by category
  const adVsSales = REAL_PRODUCTS.map((p) => {
    const spend = Math.round(jitter(240_000, 0.4) * (scale / 9.6 || 1));
    return {
      name: p.category,
      adSpend: spend,
      sales: Math.round(spend * jitter(3.8, 0.4)),
    };
  });

  // User base growth — from CSV "User Base Growth" column (5–80 new users per day per row)
  // ~12 rows/day × avg 40 → ~480/day × 30 days = ~14,400/month across all combos
  const userBase = Math.round(jitter(14_200, 0.12) * scale);
  const userGrowth = Number(jitter(18.4, 0.4).toFixed(1));

  // Revenue growth history for sparkline
  const revenueGrowth = MONTHS.slice(0, 8).map((m, i) => ({
    month: m,
    growth: Number(jitter(10 + i * 0.8, 0.5).toFixed(1)),
  }));

  return {
    ceo: {
      unitsSold: compact(unitsSold),
      unitsSoldRaw: unitsSold,
      unitsSoldDelta: Number(jitter(8.6, 0.8).toFixed(1)),
      revenue: money(revenue),
      revenueDelta: Number(jitter(11.4, 0.6).toFixed(1)),
      demandGrowth: Number(demandGrowth.toFixed(1)),
      demandDelta: Number(jitter(2.8, 1.0).toFixed(1)),
      locations: locationData,
      products: productsPerf,
      best: sorted.slice(0, 2),
      worst: sorted.slice(-2).reverse(),
    },
    coo: {
      stockoutDays,
      stockoutDelta: Number(jitter(-14.2, 0.6).toFixed(1)),
      warningCount: warningStocks.length,
      returnsRate,
      returnsUnits: compact(totalReturns),
      returnsCost: money(totalReturnCost),
      forecast,
      demandByCategory,
      warningStocks,
      returnsByProduct,
    },
    cfo: {
      avgUnitCost: `₹${avgUnitCost.toFixed(2)}`,
      avgUnitCostDelta: Number(jitter(-2.1, 0.8).toFixed(1)),
      adSpend: money(adSpend),
      adSpendDelta: Number(jitter(7.4, 0.7).toFixed(1)),
      roas,
      userBase: compact(userBase),
      userGrowth,
      monthly,
      adVsSales,
      unitCostByProduct,
      revenueGrowth,
    },
  };
}

export type DashboardData = ReturnType<typeof buildData>;
