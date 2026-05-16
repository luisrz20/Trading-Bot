// Gráfico de evolución del portfolio en el tiempo
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";
import type { Trade } from "../../types";

interface Props {
  trades: Trade[];
  initialCapital: number;
}

interface ChartPoint {
  time: string;
  value: number;
  pnl: number;
}

function buildChartData(trades: Trade[], initialCapital: number): ChartPoint[] {
  if (!trades.length) return [];
  const sorted = [...trades].sort((a, b) => new Date(a.created_at).getTime() - new Date(b.created_at).getTime());
  return sorted.map(t => ({
    time: new Date(t.created_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
    value: t.portfolio_value_after,
    pnl: t.portfolio_value_after - initialCapital,
  }));
}

export function PnLChart({ trades, initialCapital }: Props) {
  const data = buildChartData(trades, initialCapital);
  if (!data.length) return (
    <div className="card">
      <div className="card-header"><span className="text-sm font-medium text-text-primary">Portfolio Value</span></div>
      <div className="flex items-center justify-center h-40 text-text-muted text-sm font-mono">
        No trades yet — bot will populate this once the market opens
      </div>
    </div>
  );

  const lastPnl  = data[data.length - 1]?.pnl ?? 0;
  const positive = lastPnl >= 0;
  const strokeColor = positive ? "#00d47e" : "#ff4d6a";
  const fillColor   = positive ? "#00d47e" : "#ff4d6a";

  return (
    <div className="card">
      <div className="card-header flex items-center justify-between">
        <span className="text-sm font-medium text-text-primary">Portfolio Value</span>
        <span className={`text-sm font-mono font-semibold ${positive ? "text-accent-green" : "text-accent-red"}`}>
          {lastPnl >= 0 ? "+" : ""}
          {new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(lastPnl)}
        </span>
      </div>
      <div className="px-2 py-4 h-52">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data} margin={{ top: 4, right: 8, left: 0, bottom: 0 }}>
            <defs>
              <linearGradient id="pnlGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%"  stopColor={fillColor} stopOpacity={0.25} />
                <stop offset="95%" stopColor={fillColor} stopOpacity={0.0} />
              </linearGradient>
            </defs>
            <XAxis dataKey="time" tick={{ fill: "#7a8499", fontSize: 10, fontFamily: "JetBrains Mono" }} axisLine={false} tickLine={false} />
            <YAxis
              tick={{ fill: "#7a8499", fontSize: 10, fontFamily: "JetBrains Mono" }}
              axisLine={false} tickLine={false}
              tickFormatter={v => `$${(v / 1000).toFixed(0)}k`}
              width={48}
            />
            <Tooltip
              contentStyle={{ background: "#161a22", border: "1px solid #232a38", borderRadius: 8, fontFamily: "JetBrains Mono", fontSize: 12 }}
              labelStyle={{ color: "#7a8499" }}
              itemStyle={{ color: strokeColor }}
              formatter={(v: number) => [new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(v), "Value"]}
            />
            <Area type="monotone" dataKey="value" stroke={strokeColor} strokeWidth={1.5} fill="url(#pnlGrad)" dot={false} />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
