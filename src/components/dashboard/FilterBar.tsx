import { CalendarRange, MapPin, Package, RotateCcw } from "lucide-react";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Button } from "@/components/ui/button";
import {
  CATEGORIES,
  DEFAULT_FILTERS,
  LOCATIONS,
  RANGES,
  type Filters,
} from "@/lib/dashboard-data";

function FilterSelect({
  icon: Icon,
  label,
  value,
  options,
  onChange,
}: {
  icon: React.ComponentType<{ className?: string }>;
  label: string;
  value: string;
  options: readonly string[];
  onChange: (v: string) => void;
}) {
  return (
    <label className="flex min-w-0 flex-1 items-center gap-3 rounded-xl border border-border bg-surface-2/60 px-3 py-2 transition-colors hover:border-neon/40">
      <Icon className="size-4 shrink-0 text-neon" />
      <span className="hidden text-[11px] uppercase tracking-[0.14em] text-muted-foreground lg:block">
        {label}
      </span>
      <Select value={value} onValueChange={onChange}>
        <SelectTrigger className="h-8 w-full border-0 bg-transparent px-0 text-sm font-medium shadow-none focus:ring-0 focus-visible:ring-0">
          <SelectValue />
        </SelectTrigger>
        <SelectContent className="glass">
          {options.map((o) => (
            <SelectItem key={o} value={o}>
              {o}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </label>
  );
}

export function FilterBar({
  filters,
  onChange,
}: {
  filters: Filters;
  onChange: (f: Filters) => void;
}) {
  return (
    <div className="glass sticky top-4 z-20 flex flex-col gap-3 rounded-2xl p-3 md:flex-row md:items-center">
      <FilterSelect
        icon={CalendarRange}
        label="Range"
        value={filters.range}
        options={RANGES}
        onChange={(range) => onChange({ ...filters, range })}
      />
      <FilterSelect
        icon={MapPin}
        label="Location"
        value={filters.location}
        options={LOCATIONS}
        onChange={(location) => onChange({ ...filters, location })}
      />
      <FilterSelect
        icon={Package}
        label="Category"
        value={filters.category}
        options={CATEGORIES}
        onChange={(category) => onChange({ ...filters, category })}
      />
      <Button
        variant="ghost"
        size="sm"
        className="shrink-0 gap-2 text-muted-foreground hover:text-neon"
        onClick={() => onChange(DEFAULT_FILTERS)}
      >
        <RotateCcw className="size-4" />
        Reset
      </Button>
    </div>
  );
}
