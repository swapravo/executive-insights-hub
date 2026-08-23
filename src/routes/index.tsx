import { createFileRoute } from "@tanstack/react-router";
import { useState, useMemo } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { Activity, BarChart3, Briefcase, LogOut } from "lucide-react";
import { LoginScreen } from "@/components/dashboard/LoginScreen";
import { FilterBar } from "@/components/dashboard/FilterBar";
import { CeoView } from "@/components/dashboard/CeoView";
import { CooView } from "@/components/dashboard/CooView";
import { CfoView } from "@/components/dashboard/CfoView";
import { DEFAULT_FILTERS, buildData, type Filters } from "@/lib/dashboard-data";

export const Route = createFileRoute("/")({
  component: DashboardShell,
});

const VIEWS = [
  { id: "ceo", label: "CEO", description: "High-Level Strategy", icon: Briefcase },
  { id: "coo", label: "COO", description: "Day-to-Day Operations", icon: Activity },
  { id: "cfo", label: "CFO", description: "Financial Performance", icon: BarChart3 },
] as const;

function DashboardShell() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [filters, setFilters] = useState<Filters>(DEFAULT_FILTERS);
  const [activeView, setActiveView] = useState<"ceo" | "coo" | "cfo">("ceo");

  const data = useMemo(() => buildData(filters), [filters]);

  if (!isAuthenticated) {
    return <LoginScreen onSuccess={() => setIsAuthenticated(true)} />;
  }

  return (
    <div className="flex h-screen w-full bg-background text-foreground overflow-hidden">
      {/* Sidebar Navigation */}
      <aside className="w-64 border-r border-border bg-surface-2/30 backdrop-blur-xl flex flex-col hidden md:flex">
        <div className="p-6">
          <div className="flex items-center gap-3 mb-8">
            <span className="grid size-10 place-items-center rounded-xl bg-neon/15 text-neon">
              <Activity className="size-5" />
            </span>
            <div>
              <p className="font-display font-semibold text-lg leading-tight">Harvest<span className="text-gradient-neon">OS</span></p>
              <p className="text-xs text-muted-foreground">Intelligence Console</p>
            </div>
          </div>

          <nav className="space-y-2 flex-1">
            <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-4">Dashboards</p>
            {VIEWS.map((view) => {
              const Icon = view.icon;
              const isActive = activeView === view.id;
              return (
                <button
                  key={view.id}
                  onClick={() => setActiveView(view.id)}
                  className={`flex w-full items-center gap-3 rounded-xl px-4 py-3 text-left transition-all duration-200 ${
                    isActive
                      ? "bg-neon/10 text-neon shadow-[inset_2px_0_0_0_var(--neon)]"
                      : "text-muted-foreground hover:bg-surface-2 hover:text-foreground"
                  }`}
                >
                  <Icon className="size-5 shrink-0" />
                  <div>
                    <p className="text-sm font-medium">{view.label}</p>
                    <p className="text-[10px] opacity-70">{view.description}</p>
                  </div>
                </button>
              );
            })}
          </nav>
        </div>
        
        <div className="mt-auto p-6">
          <button 
            onClick={() => setIsAuthenticated(false)}
            className="flex w-full items-center gap-3 rounded-xl px-4 py-3 text-left text-sm font-medium text-muted-foreground transition-all duration-200 hover:bg-surface-2 hover:text-rose"
          >
            <LogOut className="size-4 shrink-0" />
            Log out
          </button>
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="flex flex-1 flex-col overflow-hidden relative">
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top_right,_var(--tw-gradient-stops))] from-neon/5 via-background to-background pointer-events-none" />
        
        <header className="sticky top-0 z-20 border-b border-border bg-background/80 backdrop-blur-xl px-4 py-3 sm:px-8">
          <FilterBar filters={filters} onChange={setFilters} />
          
          {/* Mobile Navigation (Simplified) */}
          <div className="md:hidden flex gap-2 mt-4 overflow-x-auto pb-2 scrollbar-none">
            {VIEWS.map(view => (
              <button
                key={view.id}
                onClick={() => setActiveView(view.id)}
                className={`px-4 py-2 rounded-full text-xs font-medium whitespace-nowrap transition-colors ${
                  activeView === view.id ? "bg-neon text-primary-foreground" : "bg-surface-2 text-muted-foreground"
                }`}
              >
                {view.label}
              </button>
            ))}
          </div>
        </header>

        <div className="flex-1 overflow-y-auto overflow-x-hidden p-4 sm:p-8">
          <AnimatePresence mode="wait">
            <motion.div
              key={activeView}
              initial={{ opacity: 0, y: 15, scale: 0.99 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: -15, scale: 0.99 }}
              transition={{ duration: 0.3, ease: "easeOut" }}
              className="w-full h-full max-w-[1600px] mx-auto"
            >
              {activeView === "ceo" && <CeoView data={data.ceo} />}
              {activeView === "coo" && <CooView data={data.coo} />}
              {activeView === "cfo" && <CfoView data={data.cfo} />}
            </motion.div>
          </AnimatePresence>
        </div>
      </main>
    </div>
  );
}
