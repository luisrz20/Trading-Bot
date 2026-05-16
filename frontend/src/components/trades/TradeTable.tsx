// Tabla de historial de trades con razonamiento expandible
import { useState } from "react";
import { ChevronDown, ChevronRight } from "lucide-react";
import type { Trade } from "../../types";

interface Props {
  trades: Trade[];
  loading: boolean;
}

function fmt(n: number) {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(n);
}

function ActionBadge({ action }: { action: "BUY" | "SELL" }) {
  return <span className={action === "BUY" ? "badge-buy" : "badge-sell"}>{action}</span>;
}

function SentimentBar({ score }: { score: number }) {
  const pct    = ((score + 1) / 2) * 100;
  const color  = score > 0.1 ? "bg-accent-green" : score < -0.1 ? "bg-accent-red" : "bg-accent-amber";
  return (
    <div className="flex items-center gap-2">
      <div className="w-16 h-1.5 bg-bg-border rounded-full overflow-hidden">
        <div className={`h-full rounded-full ${color}`} style={{ width: `${pct}%` }} />
      </div>
      <span className={`text-xs font-mono ${score > 0.1 ? "text-accent-green" : score < -0.1 ? "text-accent-red" : "text-text-secondary"}`}>
        {score > 0 ? "+" : ""}{score.toFixed(2)}
      </span>
    </div>
  );
}

function TradeRow({ trade }: { trade: Trade }) {
  const [expanded, setExpanded] = useState(false);
  const pnlPositive = trade.pnl >= 0;

  return (
    <>
      <tr
        className="border-b border-bg-border/50 hover:bg-bg-hover transition-colors cursor-pointer"
        onClick={() => setExpanded(e => !e)}
      >
        <td className="px-4 py-3">
          {expanded ? <ChevronDown size={14} className="text-text-muted" /> : <ChevronRight size={14} className="text-text-muted" />}
        </td>
        <td className="px-4 py-3 text-xs font-mono text-text-secondary">
          {new Date(trade.created_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" })}
        </td>
        <td className="px-4 py-3 font-mono font-semibold text-accent-blue">{trade.ticker}</td>
        <td className="px-4 py-3"><ActionBadge action={trade.action} /></td>
        <td className="px-4 py-3 font-mono text-text-primary">{fmt(trade.price)}</td>
        <td className="px-4 py-3 font-mono text-text-secondary">{trade.shares.toFixed(4)}</td>
        <td className="px-4 py-3 font-mono text-text-primary">{fmt(trade.total_value)}</td>
        <td className="px-4 py-3">
          <SentimentBar score={trade.news_sentiment} />
        </td>
        <td className="px-4 py-3">
          <span className={`font-mono font-medium text-sm ${pnlPositive ? "text-accent-green" : "text-accent-red"}`}>
            {trade.pnl !== 0 ? (pnlPositive ? "+" : "") + fmt(trade.pnl) : "—"}
          </span>
        </td>
      </tr>
      {expanded && (
        <tr className="bg-bg-surface border-b border-bg-border/30 animate-fade-in">
          <td colSpan={9} className="px-8 py-3">
            <div className="space-y-2">
              <div className="text-xs text-text-secondary font-sans uppercase tracking-wider">Decision reasoning</div>
              <p className="text-sm text-text-primary font-mono leading-relaxed bg-bg-card rounded-lg px-4 py-3 border border-bg-border">
                {trade.reasoning}
              </p>
              <div className="flex gap-6 text-xs font-mono text-text-secondary">
                <span>Technical: <span className={trade.technical_score >= 0 ? "text-accent-green" : "text-accent-red"}>{trade.technical_signal} ({trade.technical_score > 0 ? "+" : ""}{trade.technical_score.toFixed(3)})</span></span>
                <span>News sentiment: <span className={trade.news_sentiment >= 0 ? "text-accent-green" : "text-accent-red"}>{trade.news_sentiment > 0 ? "+" : ""}{trade.news_sentiment.toFixed(3)}</span></span>
              </div>
            </div>
          </td>
        </tr>
      )}
    </>
  );
}

export function TradeTable({ trades, loading }: Props) {
  if (loading) return (
    <div className="card">
      <div className="card-header"><span className="text-sm font-medium text-text-primary">Trade History</span></div>
      <div className="p-8 text-center text-text-muted font-mono text-sm">Loading...</div>
    </div>
  );

  return (
    <div className="card">
      <div className="card-header flex items-center justify-between">
        <span className="text-sm font-medium text-text-primary">Trade History</span>
        <span className="text-xs text-text-secondary font-mono">{trades.length} trades · click row to expand reasoning</span>
      </div>
      {trades.length === 0 ? (
        <div className="p-8 text-center text-text-muted font-mono text-sm">
          No trades executed yet
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-bg-border">
                <th className="w-8" />
                {["Time", "Ticker", "Action", "Price", "Shares", "Total", "News Sentiment", "P&L"].map(h => (
                  <th key={h} className="px-4 py-3 text-left text-xs text-text-secondary font-sans uppercase tracking-wider whitespace-nowrap">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {trades.map(t => <TradeRow key={t.uuid} trade={t} />)}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
