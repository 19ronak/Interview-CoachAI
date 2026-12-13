import { AlertTriangle } from "lucide-react";

export function Loading({ label = "Loading your workspace…" }: { label?: string }) {
  return <div className="loading-wrap"><div><div className="spinner" /><p>{label}</p></div></div>;
}

export function ErrorState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return <div className="panel empty-state"><AlertTriangle size={25} color="#fca5a5" /><h3>We hit a snag</h3><p>{message}</p>{onRetry && <button className="button button-secondary" onClick={onRetry}>Try again</button>}</div>;
}

export function ErrorNotice({ children }: { children: React.ReactNode }) {
  return <div className="error-box" role="alert">{children}</div>;
}
