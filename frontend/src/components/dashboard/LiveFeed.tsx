// Feed de actividad en tiempo real — últimas 10 acciones del bot
import { useEffect, useRef } from "react";
import { Zap } from "lucide-react";

interface FeedItem {
  id: string;
  time: string;
  text: string;
  type: "trade" | "cycle" | "info";
}

interface Props {
  items: FeedItem[];
}

export function LiveFeed({ items }: Props) {
  const bottomRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [items]);

  return (
    <div className="card flex flex-col h-64">
      <div className="card-header flex items-center gap-2">
        <Zap size={13} className="text-accent-amber" />
        <span className="text-sm font-medium text-text-primary">Live Activity</span>
        <span className="ml-auto w-1.5 h-1.5 rounded-full bg-accent-green animate-pulse-slow" />
      </div>
      <div className="flex-1 overflow-y-auto p-3 space-y-1 font-mono text-xs">
        {items.length === 0 && (
          <div className="text-text-muted text-center mt-8">Waiting for bot activity...</div>
        )}
        {items.map(item => (
          <div key={item.id} className="flex gap-2 items-start animate-slide-up">
            <span className="text-text-muted shrink-0">{item.time}</span>
            <span className={
              item.type === "trade" ? "text-accent-blue" :
              item.type === "cycle" ? "text-accent-amber" : "text-text-secondary"
            }>
              {item.text}
            </span>
          </div>
        ))}
        <div ref={bottomRef} />
      </div>
    </div>
  );
}

export type { FeedItem };
