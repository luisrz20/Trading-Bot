// Barra superior de estado del bot — siempre visible
import { Activity, Clock, Zap, AlertCircle } from "lucide-react";
import type { BotStatus } from "../../types";

interface Props {
  status: BotStatus | null;
  onStart: () => void;
  onStop: () => void;
  actionLoading: boolean;
}

export function BotStatusBar({ status, onStart, onStop, actionLoading }: Props) {
  if (!status) return null;

  const claudePct = Math.round((status.anthropic_calls_today / status.anthropic_daily_limit) * 100);
  const newsPct   = Math.round((status.newsapi_calls_today / status.newsapi_daily_limit) * 100);

  return (
    <div className="card px-5 py-3 flex flex-wrap items-center gap-4">
      {/* Bot on/off */}
      <div className="flex items-center gap-2">
        <span className={`w-2 h-2 rounded-full ${status.running ? "bg-accent-green animate-pulse-slow" : "bg-text-muted"}`} />
        <span className="text-sm font-mono font-medium text-text-primary">
          {status.running ? "BOT ACTIVE" : "BOT STOPPED"}
        </span>
      </div>

      {/* Market status */}
      <div className="flex items-center gap-1.5 text-xs font-mono">
        <Activity size={12} className={status.market_open ? "text-accent-green" : "text-text-muted"} />
        <span className={status.market_open ? "text-accent-green" : "text-text-secondary"}>
          {status.market_open ? "MARKET OPEN" : "MARKET CLOSED"}
        </span>
      </div>

      {/* Cycles */}
      <div className="flex items-center gap-1.5 text-xs font-mono text-text-secondary">
        <Zap size={12} className="text-accent-amber" />
        <span>{status.cycles_today} cycles today</span>
      </div>

      {/* Last cycle */}
      {status.last_cycle_at && (
        <div className="flex items-center gap-1.5 text-xs font-mono text-text-secondary">
          <Clock size={12} />
          <span>Last: {new Date(status.last_cycle_at).toLocaleTimeString()}</span>
        </div>
      )}

      {/* API usage bars */}
      <div className="flex items-center gap-3 ml-auto">
        <UsageBar label="Claude" pct={claudePct} used={status.anthropic_calls_today} limit={status.anthropic_daily_limit} />
        <UsageBar label="NewsAPI" pct={newsPct} used={status.newsapi_calls_today} limit={status.newsapi_daily_limit} />
      </div>

      {/* Start / Stop */}
      <button
        onClick={status.running ? onStop : onStart}
        disabled={actionLoading}
        className={status.running ? "btn-danger" : "btn-success"}
      >
        {actionLoading ? "..." : status.running ? "Stop Bot" : "Start Bot"}
      </button>
    </div>
  );
}

function UsageBar({ label, pct, used, limit }: { label: string; pct: number; used: number; limit: number }) {
  const barColor = pct >= 80 ? "bg-accent-red" : pct >= 60 ? "bg-accent-amber" : "bg-accent-green";
  return (
    <div className="flex flex-col gap-1 min-w-[80px]">
      <div className="flex items-center justify-between text-xs font-mono text-text-secondary">
        <span>{label}</span>
        <span>{used}/{limit}</span>
      </div>
      <div className="h-1 bg-bg-border rounded-full overflow-hidden">
        <div className={`h-full rounded-full transition-all ${barColor}`} style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}
