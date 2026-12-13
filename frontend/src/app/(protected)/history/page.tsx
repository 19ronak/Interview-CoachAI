"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, History as HistoryIcon } from "lucide-react";
import { apiRequest } from "@/lib/api";

type Item = { id: string; interview_type: string; difficulty: string; status: string; overall_score: number | null; questions_answered: number; max_questions: number; started_at?: string; ended_at?: string };

export default function HistoryPage() {
  const [items, setItems] = useState<Item[] | null>(null);
  const [error, setError] = useState("");
  useEffect(() => { void apiRequest<{ items: Item[] }>("/api/interviews/history").then(result => setItems(result.items)).catch(reason => setError(reason instanceof Error ? reason.message : "Unable to load history.")); }, []);
  return <><div className="page-heading"><div><div className="eyebrow"><HistoryIcon size={13} /> INTERVIEW HISTORY</div><h1>Your practice, over time.</h1><p className="muted">Completed sessions are stored locally by the backend so you can revisit your progress.</p></div><Link href="/practice" className="button button-primary">New practice <ArrowRight size={14} /></Link></div>{error && <div className="error-box">{error}</div>}{items && !items.length && <div className="panel empty-state"><HistoryIcon size={25} /><h3>No completed sessions yet</h3><p>Finish a practice interview and your report will appear here.</p><Link href="/practice" className="button button-primary">Start your first practice</Link></div>}{items && items.length > 0 && <section className="panel history-table-wrap"><div className="history-table" role="table" aria-label="Interview history"><div className="history-row history-head" role="row"><span>Session</span><span>Level</span><span>Score</span><span>Questions</span><span>Date</span></div>{items.map(item => <Link href={`/report/${encodeURIComponent(item.id)}`} className="history-row" role="row" key={item.id}><strong>{item.interview_type}</strong><span className="difficulty-chip">{item.difficulty}</span><strong>{item.overall_score === null ? "—" : `${item.overall_score.toFixed(1)}/10`}</strong><span>{item.questions_answered}/{item.max_questions}</span><span>{item.ended_at ? new Date(item.ended_at).toLocaleDateString() : "—"}</span></Link>)}</div></section>}</>;
}
