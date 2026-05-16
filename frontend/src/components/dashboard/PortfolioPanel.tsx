import { TrendingUp, TrendingDown, DollarSign, Layers } from "lucide-react";
import type { Portfolio } from "../../types";
import { StatCard } from "./StatCard";

interface Props {
  portfolio: Portfolio | null;
  loading: boolean;
}

function fmt(n: number) {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", minimumFractionDigits: 2 }).format(n);
}
function fmtPct(n: number) {
  return `${n >= 0 ? "+" : ""}${n.toFixed(2)}%`;
}

export function PortfolioPanel({ portfolio, loading }: Props) {
  if (loading) return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
      {[...Array(4)].map((_, i) => (
        <div key={i} className="card px-5 py-4 h-24 animate-pulse bg-bg-card" />
      ))}
    </div>
  );

  if (!portfolio) return null;

  const pnlTrend = portfolio.total_pnl >= 0 ? "up" : "down";

  return (
    <div className="space-y-3">
      {/* Stats row */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
        <StatCard
          label="Total Value"
          value={fmt(portfolio.total_value)}
          sub={`Initial: ${fmt(portfolio.initial_capital)}`}
          trend="flat"
          icon={<DollarSign size={14} />}
        />
        <StatCard
          label="Total P&L"
          value={fmt(portfolio.total_pnl)}
          sub={fmtPct(portfolio.total_pnl_pct)}
          trend={pnlTrend}
          icon={pnlTrend === "up" ? <TrendingUp size={14} /> : <TrendingDown size={14} />}
        />
        <StatCard
          label="Cash Available"
          value={fmt(portfolio.cash)}
          sub={`${((portfolio.cash / portfolio.total_value) * 100).toFixed(1)}% of portfolio`}
          trend="flat"
          icon={<DollarSign size={14} />}
        />
        <StatCard
          label="Open Positions"
          value={String(portfolio.positions.length)}
          sub={`Market value: ${fmt(portfolio.total_market_value)}`}
          trend="flat"
          icon={<Layers size={14} />}
        />
      </div>

      {/* Positions table */}
      {portfolio.positions.length > 0 && (
        <div className="card">
          <div className="card-header flex items-center justify-between">
            <span className="text-sm font-medium text-text-primary">Open Positions</span>
            <span className="text-xs text-text-secondary font-mono">{portfolio.positions.length} active</span>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-bg-border">
                  {["Ticker", "Shares", "Avg Price", "Current", "Market Value", "Unrealized P&L"].map(h => (
                    <th key={h} className="px-4 py-3 text-left text-xs text-text-secondary font-sans uppercase tracking-wider">{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {portfolio.positions.map(pos => {
                  const pnlPositive = pos.unrealized_pnl >= 0;
                  return (
                    <tr key={pos.ticker} className="border-b border-bg-border/50 hover:bg-bg-hover transition-colors">
                      <td className="px-4 py-3">
                        <span className="font-mono font-semibold text-accent-blue">{pos.ticker}</span>
                      </td>
                      <td className="px-4 py-3 font-mono text-text-primary">{pos.shares.toFixed(4)}</td>
                      <td className="px-4 py-3 font-mono text-text-secondary">{fmt(pos.avg_buy_price)}</td>
                      <td className="px-4 py-3 font-mono text-text-primary">{fmt(pos.current_price)}</td>
                      <td className="px-4 py-3 font-mono text-text-primary">{fmt(pos.market_value)}</td>
                      <td className="px-4 py-3">
                        <div className={`font-mono font-medium ${pnlPositive ? "text-accent-green" : "text-accent-red"}`}>
                          {fmt(pos.unrealized_pnl)}
                          <span className="text-xs ml-1 opacity-70">({fmtPct(pos.unrealized_pnl_pct)})</span>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
