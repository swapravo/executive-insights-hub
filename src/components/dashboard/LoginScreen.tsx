import { useState } from "react";
import { KeyRound, Loader2, LockKeyhole, Sparkles, User } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

export function LoginScreen({ onSuccess }: { onSuccess: () => void }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  function submit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setBusy(true);
    window.setTimeout(() => {
      if (username.trim() === "admin" && password === "admin") {
        onSuccess();
      } else {
        setBusy(false);
        setError("Invalid credentials. Try admin / admin.");
      }
    }, 650);
  }

  return (
    <main className="relative flex min-h-screen items-center justify-center overflow-hidden px-4 py-12">
      <div className="grid-noise absolute inset-0 opacity-60" />
      <div className="animate-float absolute -left-24 top-1/4 size-[26rem] rounded-full bg-neon/20 blur-[130px]" />
      <div
        className="animate-float absolute -right-20 bottom-0 size-[24rem] rounded-full bg-violet/25 blur-[130px]"
        style={{ animationDelay: "-3s" }}
      />

      <div className="animate-fade-up glass relative w-full max-w-md rounded-3xl p-8 sm:p-10">
        <div className="flex items-center gap-3">
          <span className="grid size-11 place-items-center rounded-xl bg-neon/15 text-neon">
            <Sparkles className="size-5" />
          </span>
          <div>
            <p className="font-display text-lg font-semibold">Harvest<span className="text-gradient-neon">OS</span></p>
            <p className="text-xs text-muted-foreground">C-Suite Intelligence Console</p>
          </div>
        </div>

        <h1 className="mt-8 text-2xl font-semibold sm:text-3xl">Welcome back</h1>
        <p className="mt-2 text-sm text-muted-foreground">
          Sign in to view live performance across the FMCG portfolio.
        </p>

        <form onSubmit={submit} className="mt-8 space-y-4">
          <div className="space-y-2">
            <Label htmlFor="username" className="text-xs uppercase tracking-[0.14em] text-muted-foreground">
              Username
            </Label>
            <div className="relative">
              <User className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
              <Input
                id="username"
                autoComplete="username"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="admin"
                className="h-11 bg-surface-2/70 pl-9"
              />
            </div>
          </div>

          <div className="space-y-2">
            <Label htmlFor="password" className="text-xs uppercase tracking-[0.14em] text-muted-foreground">
              Password
            </Label>
            <div className="relative">
              <LockKeyhole className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
              <Input
                id="password"
                type="password"
                autoComplete="current-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••"
                className="h-11 bg-surface-2/70 pl-9"
              />
            </div>
          </div>

          {error ? <p className="text-sm font-medium text-rose">{error}</p> : null}

          <Button
            type="submit"
            disabled={busy}
            className="h-11 w-full gap-2 bg-neon text-primary-foreground transition-transform duration-200 hover:bg-neon/90 hover:scale-[1.01]"
          >
            {busy ? <Loader2 className="size-4 animate-spin" /> : <KeyRound className="size-4" />}
            {busy ? "Verifying" : "Enter dashboard"}
          </Button>
        </form>

        <p className="mt-6 rounded-xl border border-border bg-surface-2/50 px-3 py-2 text-center text-xs text-muted-foreground">
          Demo access — username <span className="text-neon">admin</span> · password{" "}
          <span className="text-neon">admin</span>
        </p>
      </div>
    </main>
  );
}
