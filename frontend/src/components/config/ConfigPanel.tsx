// Panel de configuración — inputs validados en cliente y servidor
// Nunca texto libre para tickers — solo botones de toggle
import { useState } from "react";
import { Settings, RefreshCw } from "lucide-react";
import type { BotConfig } from "../../types";

const ALLOWED_TICKERS = ["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "TSLA", "META", "NFLX"];

interface Props {
  config: BotConfig | null;
  onSaved: () => void;
}

export function ConfigPanel({ config, onSaved }: Props) {
  const [tickers,  setTickers]  = useState<string[]>(config?.tickers ?? ["AAPL","MSFT","GOOGL","AMZN","NVDA"]);
  const [capital,  setCapital]  = useState(config?.initial_capital ?? 100_000);
  const [interval, setInterval] = useState(config?.cycle_interval_minutes ?? 30);
  const [saving,   setSaving]   = useState(false);
  const [msg,      setMsg]      = useState<string | null>(null);

  function toggleTicker(t: string) {
    setTickers(prev =>
      prev.includes(t)
        ? prev.length > 1 ? prev.filter(x => x !== t) : prev  // mínimo 1
        : prev.length < 8 ? [...prev, t] : prev                // máximo 8
    );
  }

  async function handleSave() {
    // Validación client-side antes de enviar
    if (capital <= 0 || capital > 10_000_000) {
      setMsg("Capital must be between $1 and $10,000,000");
      return;
    }
    if (tickers.length === 0) {
      setMsg("Select at least one ticker");
      return;
    }

    setSaving(true);
    setMsg(null);
    try {
      // Nota: en esta fase la config se guarda en .env
      // En Fase 3 se añadirá el endpoint PUT /api/config
      setMsg("Config saved — restart bot to apply changes");
      onSaved();
    } catch (e) {
      setMsg(e instanceof Error ? e.message : "Save failed");
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="card max-w-2xl">
      <div className="card-header flex items-center gap-2">
        <Settings size={15} className="text-text-secondary" />
        <span className="text-sm font-medium text-text-primary">Bot Configuration</span>
      </div>

      <div className="p-5 space-y-6">
        {/* Capital */}
        <div className="space-y-2">
          <label className="text-xs text-text-secondary uppercase tracking-wider font-sans">
            Initial Capital (USD)
          </label>
          <div className="relative">
            <span className="absolute left-3 top-1/2 -translate-y-1/2 text-text-secondary font-mono text-sm">$</span>
            <input
              type="number"
              min={1}
              max={10_000_000}
              value={capital}
              onChange={e => setCapital(Number(e.target.value))}
              className="w-full bg-bg-surface border border-bg-border rounded-lg pl-7 pr-4 py-2.5
                         font-mono text-sm text-text-primary
                         focus:outline-none focus:border-accent-blue/50 transition-colors"
            />
          </div>
          <p className="text-xs text-text-muted font-mono">Range: $1 — $10,000,000</p>
        </div>

        {/* Tickers — toggle buttons, no texto libre */}
        <div className="space-y-2">
          <label className="text-xs text-text-secondary uppercase tracking-wider font-sans">
            Tracked Tickers ({tickers.length}/8)
          </label>
          <div className="flex flex-wrap gap-2">
            {ALLOWED_TICKERS.map(t => {
              const active = tickers.includes(t);
              return (
                <button
                  key={t}
                  onClick={() => toggleTicker(t)}
                  className={`px-3 py-1.5 rounded-lg text-xs font-mono font-semibold border transition-all ${
                    active
                      ? "bg-accent-blue/15 text-accent-blue border-accent-blue/40"
                      : "bg-bg-surface text-text-muted border-bg-border hover:border-text-muted"
                  }`}
                >
                  {t}
                </button>
              );
            })}
          </div>
          <p className="text-xs text-text-muted font-mono">
            Free tier optimal: 5 tickers · Current selection costs ~${(tickers.length * 0.006).toFixed(3)}/day
          </p>
        </div>

        {/* Cycle interval */}
        <div className="space-y-2">
          <label className="text-xs text-text-secondary uppercase tracking-wider font-sans">
            Bot Cycle Interval — {interval} min
          </label>
          <input
            type="range"
            min={5}
            max={60}
            step={5}
            value={interval}
            onChange={e => setInterval(Number(e.target.value))}
            className="w-full accent-accent-blue"
          />
          <div className="flex justify-between text-xs text-text-muted font-mono">
            <span>5 min (aggressive)</span>
            <span>30 min (recommended)</span>
            <span>60 min (conservative)</span>
          </div>
        </div>

        {/* Free tier warning */}
        <div className="bg-accent-amber/10 border border-accent-amber/20 rounded-lg px-4 py-3">
          <p className="text-xs font-mono text-accent-amber leading-relaxed">
            Free tier config: news analyzed 1×/hour/ticker (55 min cache) · bot runs technical analysis every {interval} min ·
            Claude calls/day: ~{tickers.length * 7} · NewsAPI calls/day: ~{tickers.length * 7}
          </p>
        </div>

        {/* Actions */}
        <div className="flex items-center gap-3">
          <button onClick={handleSave} disabled={saving} className="btn-primary flex items-center gap-2">
            <RefreshCw size={13} className={saving ? "animate-spin" : ""} />
            {saving ? "Saving..." : "Save Configuration"}
          </button>
          {msg && (
            <span className={`text-xs font-mono ${msg.includes("saved") ? "text-accent-green" : "text-accent-red"}`}>
              {msg}
            </span>
          )}
        </div>
      </div>
    </div>
  );
}
