import { useState, useCallback, useId } from "react";
import { LayoutDashboard, History, Settings, Bot } from "lucide-react";

import { BotStatusBar }   from "./components/dashboard/BotStatusBar";
import { PortfolioPanel } from "./components/dashboard/PortfolioPanel";
import { PnLChart }       from "./components/dashboard/PnLChart";
import { LiveFeed }       from "./components/dashboard/LiveFeed";
import { TradeTable }     from "./components/trades/TradeTable";
import { ConfigPanel }    from "./components/config/ConfigPanel";

import { usePolling }    from "./hooks/usePolling";
import { useWebSocket }  from "./hooks/useWebSocket";

import {
  getPortfolio, getTrades, getBotStatus,
  getBotConfig, startBot, stopBot
} from "./services/api";

import type { WsEvent, Trade } from "./types";
import type { FeedItem } from "./components/dashboard/LiveFeed";

type Tab = "dashboard" | "trades" | "config";

const NAV: { id: Tab; label: string; icon: typeof LayoutDashboard }[] = [
  { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
  { id: "trades",    label: "Trades",    icon: History },
  { id: "config",    label: "Config",    icon: Settings },
];

export default function App() {
  const [tab,           setTab]           = useState<Tab>("dashboard");
  const [feedItems,     setFeedItems]     = useState<FeedItem[]>([]);
  const [actionLoading, setActionLoading] = useState(false);
  const [liveTradeIds,  setLiveTradeIds]  = useState<Set<number>>(new Set());
  const uid = useId();

  // Polling data
  const portfolio = usePolling(getPortfolio, 15_000);
  const trades    = usePolling(() => getTrades(100), 20_000);
  const status    = usePolling(getBotStatus, 5_000);
  const config    = usePolling(getBotConfig,  30_000);

  // WebSocket — push updates del bot
  const handleWs = useCallback((event: WsEvent) => {
    const time = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });

    if (event.event === "new_trade") {
      const d = event.data as Partial<Trade> & { action?: string; ticker?: string; price?: number; shares?: number };
      const text = `${d.action} ${d.ticker} — ${d.shares?.toFixed(4)} shares @ $${d.price?.toFixed(2)}`;
      setFeedItems(prev => [...prev.slice(-49), { id: `${uid}-${Date.now()}`, time, text, type: "trade" }]);
      // Refrescar trades y portfolio
      void trades.refetch();
      void portfolio.refetch();
    }

    if (event.event === "cycle_complete") {
      const d = event.data as { cycles_today?: number };
      setFeedItems(prev => [...prev.slice(-49), {
        id: `${uid}-${Date.now()}`,
        time,
        text: `Cycle #${d.cycles_today ?? "?"} complete`,
        type: "cycle",
      }]);
      void status.refetch();
    }
  }, [uid, trades, portfolio, status]);

  useWebSocket(handleWs);

  async function handleStart() {
    setActionLoading(true);
    try { await startBot(); await status.refetch(); } finally { setActionLoading(false); }
  }
  async function handleStop() {
    setActionLoading(true);
    try { await stopBot(); await status.refetch(); } finally { setActionLoading(false); }
  }

  return (
    <div className="min-h-screen bg-bg-base text-text-primary font-sans">
      {/* Top navigation */}
      <header className="border-b border-bg-border bg-bg-surface sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6">
          <div className="flex items-center gap-6 h-14">
            {/* Logo */}
            <div className="flex items-center gap-2 shrink-0">
              <Bot size={18} className="text-accent-green" />
              <span className="font-mono font-semibold text-text-primary tracking-tight">TRADING BOT</span>
              <span className="text-xs font-mono text-text-muted ml-1">paper</span>
            </div>

            {/* Nav tabs */}
            <nav className="flex items-center gap-1">
              {NAV.map(({ id, label, icon: Icon }) => (
                <button
                  key={id}
                  onClick={() => setTab(id)}
                  className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm transition-colors ${
                    tab === id
                      ? "bg-bg-hover text-text-primary"
                      : "text-text-secondary hover:text-text-primary hover:bg-bg-hover/50"
                  }`}
                >
                  <Icon size={14} />
                  {label}
                </button>
              ))}
            </nav>

            {/* Market status pill */}
            <div className="ml-auto">
              {status.data && (
                <span className={`text-xs font-mono px-2 py-1 rounded border ${
                  status.data.market_open
                    ? "text-accent-green border-accent-green/30 bg-accent-green-dim"
                    : "text-text-secondary border-bg-border bg-bg-card"
                }`}>
                  {status.data.market_open ? "● NYSE OPEN" : "○ NYSE CLOSED"}
                </span>
              )}
            </div>
          </div>
        </div>
      </header>

      {/* Main content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 py-6 space-y-4">

        {/* Bot status bar — always visible */}
        <BotStatusBar
          status={status.data}
          onStart={handleStart}
          onStop={handleStop}
          actionLoading={actionLoading}
        />

        {/* Dashboard tab */}
        {tab === "dashboard" && (
          <div className="space-y-4 animate-fade-in">
            <PortfolioPanel
              portfolio={portfolio.data}
              loading={portfolio.loading}
            />
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
              <div className="lg:col-span-2">
                <PnLChart
                  trades={trades.data ?? []}
                  initialCapital={portfolio.data?.initial_capital ?? 100_000}
                />
              </div>
              <LiveFeed items={feedItems} />
            </div>
          </div>
        )}

        {/* Trades tab */}
        {tab === "trades" && (
          <div className="animate-fade-in">
            <TradeTable
              trades={trades.data ?? []}
              loading={trades.loading}
            />
          </div>
        )}

        {/* Config tab */}
        {tab === "config" && (
          <div className="animate-fade-in">
            <ConfigPanel
              config={config.data}
              onSaved={() => { void config.refetch(); void status.refetch(); }}
            />
          </div>
        )}
      </main>
    </div>
  );
}
