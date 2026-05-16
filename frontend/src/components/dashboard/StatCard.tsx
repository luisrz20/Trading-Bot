// Tarjeta de métrica individual del dashboard
import type { ReactNode } from "react";

interface Props {
  label: string;
  value: string;
  sub?: string;
  trend?: "up" | "down" | "flat";
  icon?: ReactNode;
}

export function StatCard({ label, value, sub, trend = "flat", icon }: Props) {
  const trendClass =
    trend === "up" ? "stat-up" :
    trend === "down" ? "stat-down" : "stat-flat";

  return (
    <div className="card px-5 py-4 flex flex-col gap-1 animate-fade-in">
      <div className="flex items-center justify-between">
        <span className="text-xs text-text-secondary uppercase tracking-widest font-sans">{label}</span>
        {icon && <span className="text-text-muted">{icon}</span>}
      </div>
      <span className={`text-2xl font-mono font-semibold ${trendClass}`}>{value}</span>
      {sub && <span className="text-xs text-text-secondary font-mono">{sub}</span>}
    </div>
  );
}
