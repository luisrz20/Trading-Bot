export interface Trade {
  id: number;
  uuid: string;
  ticker: string;
  action: "BUY" | "SELL";
  shares: number;
  price: number;
  total_value: number;
  technical_signal: string;
  technical_score: number;
  news_sentiment: number;
  final_signal: string;
  reasoning: string;
  pnl: number;
  portfolio_value_after: number;
  created_at: string;
}

export interface Position {
  ticker: string;
  shares: number;
  avg_buy_price: number;
  current_price: number;
  market_value: number;
  unrealized_pnl: number;
  unrealized_pnl_pct: number;
}

export interface Portfolio {
  cash: number;
  initial_capital: number;
  positions: Position[];
  total_market_value: number;
  total_value: number;
  total_pnl: number;
  total_pnl_pct: number;
  updated_at: string;
}

export interface TradeStats {
  total_trades: number;
  total_pnl: number;
}

export interface BotStatus {
  running: boolean;
  market_open: boolean;
  last_cycle_at: string | null;
  next_cycle_at: string | null;
  cycles_today: number;
  anthropic_calls_today: number;
  newsapi_calls_today: number;
  anthropic_daily_limit: number;
  newsapi_daily_limit: number;
}

export interface BotConfig {
  initial_capital: number;
  tickers: string[];
  cycle_interval_minutes: number;
  news_cache_ttl_minutes: number;
  bot_running: boolean;
  market_open: boolean;
}

export interface WsEvent {
  event: "new_trade" | "cycle_complete" | "portfolio_update";
  data: Record<string, unknown>;
}
