"use client";

import { useCallback, useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { ArrowRight, Award, CheckCircle2, ClipboardList, Heart, Target } from "lucide-react";
import { apiRequest, displayText, questionText } from "@/lib/api";
import { ErrorState, Loading } from "@/components/ui";
import type { Evaluation, SessionResponse, Turn } from "@/types/interview";

function list(value: unknown): string[] {
  if (Array.isArray(value)) return value.map(item => typeof item === "string" ? item : displayText(item));
  if (typeof value === "string" && value.trim()) return [value];
  return [];
}
function number(value: unknown): number | null { const result = Number(value); return Number.isFinite(result) ? result : null; }
function scoreLabel(value: number | null) { return value === null ? "—" : `${value}/10`; }
const dimensionDescriptions: Record<string, string> = {
  accuracy: "Correctness and precision of the facts or concepts in your answer.",
  relevance: "How directly your answer addressed what the interviewer asked.",
  clarity: "How easy it was to understand your main point and explanation.",
  completeness: "Whether you included enough reasoning, detail, and an example.",
  technical_understanding: "How well you demonstrated understanding of the underlying technical idea.",
  communication: "How effectively you expressed and connected your ideas.",
  confidence: "How directly and assuredly you presented your response.",
  structure: "How logically your answer moved from point to explanation and evidence.",
  "technical performance": "Combined view of accuracy, technical understanding, and completeness.",
  "communication performance": "Combined view of clarity, communication, and confidence.",
};

export default function ReportPage() {
  const { id: rawId } = useParams<{ id: string }>();
  const id = String(rawId);
  const [session, setSession] = useState<SessionResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const load = useCallback(async () => {
    setLoading(true); setError("");
    try { setSession(await apiRequest<SessionResponse>(`/api/interviews/${encodeURIComponent(id)}/report`)); }
    catch (reason) { setError(reason instanceof Error ? reason.message : "Unable to load this report. It may have expired or the backend may have restarted."); }
    finally { setLoading(false); }
  }, [id]);
  useEffect(() => { void load(); }, [load]);

  const report = session?.report;
  const score = number(report?.overall_score);
  const turns: Turn[] = session?.turns ?? [];
  const dimensions = report?.dimension_scores ?? {};
  const strengths = list(report?.strong_areas);
  const improvements = list(report?.areas_for_improvement);
  const recommendations = list(report?.recommended_preparation);
  const followUpCount = number(report?.follow_ups);
  const count = report?.questions_answered ?? session?.questions_answered ?? turns.filter(turn => turn.answer).length;
  const performance = [
    ...Object.entries(dimensions),
    ...(number(report?.technical_performance) !== null ? [["Technical performance", number(report?.technical_performance) as number] as [string, number]] : []),
    ...(number(report?.communication_performance) !== null ? [["Communication performance", number(report?.communication_performance) as number] as [string, number]] : []),
  ];

  if (loading) return <Loading label="Gathering your practice notes…" />;
  if (error) return <><div className="page-heading"><div><div className="eyebrow">YOUR PRACTICE NOTES</div><h1>This report isn’t available.</h1><p className="muted">Completed reports are normally saved in the local SQLite database. A report may be unavailable if the session was not saved or the database was reset or cannot be reached.</p></div><Link href="/practice" className="button button-primary">Start fresh</Link></div><ErrorState message={error} onRetry={() => void load()} /></>;
  if (!session) return <ErrorState message="We couldn’t find a report for this session." onRetry={() => void load()} />;

  return <>
    <div className="page-heading"><div><div className="eyebrow"><Heart size={13} /> SESSION COMPLETE</div><h1>Look how far you got.</h1><p className="muted">Take a moment to notice what worked. Choose one practical thing to carry into your next conversation.</p></div><Link href="/practice" className="button button-primary">Practice again <ArrowRight size={14} /></Link></div>
    <div className="report-stats"><div className="report-stat"><span>OVERALL SCORE</span><strong>{scoreLabel(score)}</strong><small>{score === null ? "No overall score provided" : "A snapshot of this session"}</small></div><div className="report-stat"><span>QUESTIONS ANSWERED</span><strong>{count}</strong><small>{session.max_questions ? `Out of ${session.max_questions} questions` : "In this practice"}</small></div><div className="report-stat"><span>YOUR PRACTICE FOCUS</span><strong style={{ fontSize: 18 }}>{session.interview_type}</strong><small>{session.difficulty} challenge</small></div></div>

    {performance.length > 0 && <section className="panel"><div className="panel-kicker">THE DETAILS</div><h2 className="panel-title">What each score means.</h2><p className="panel-desc">Scores are a guide, not a hiring decision. Each dimension describes one part of your interview answer.</p><div className="dimension-bars">{performance.map(([key, value]) => { const n = number(value); const label = key.replaceAll("_", " "); const pct = n === null ? 0 : Math.max(0, Math.min(100, Math.round(n * 10))); return <div className="dimension-row" key={key}><div className="dimension-label"><span>{label}</span><strong>{n === null ? displayText(value) : scoreLabel(n)}</strong></div><div className="bar-bg" role="progressbar" aria-label={`${label} score`} aria-valuenow={pct} aria-valuemin={0} aria-valuemax={100}><div style={{ width: `${pct}%` }} /></div><p className="dimension-description">{dimensionDescriptions[key.toLowerCase()] || "A measure of how this part of your interview performance came across."}</p></div>; })}</div></section>}

    {(strengths.length > 0 || improvements.length > 0) && <div className="report-columns">{strengths.length > 0 && <section className="panel"><div className="panel-kicker"><CheckCircle2 size={12} style={{ display: "inline", marginRight: 5 }} /> KEEP BUILDING ON THIS</div><h2 className="panel-title">Your strengths</h2><ul className="list-clean">{strengths.map((item, index) => <li key={index}>{item}</li>)}</ul></section>}{improvements.length > 0 && <section className="panel"><div className="panel-kicker"><Target size={12} style={{ display: "inline", marginRight: 5 }} /> ONE AREA TO GROW</div><h2 className="panel-title">Growth areas</h2><ul className="list-clean">{improvements.map((item, index) => <li key={index}>{item}</li>)}</ul></section>}</div>}
    {recommendations.length > 0 && <section className="panel" style={{ marginTop: 15 }}><div className="panel-kicker"><Award size={12} style={{ display: "inline", marginRight: 5 }} /> YOUR NEXT LITTLE STEPS</div><h2 className="panel-title">Recommended preparation</h2><ul className="list-clean">{recommendations.map((item, index) => <li key={index}>{item}</li>)}</ul></section>}
    {followUpCount !== null && <div className="notice-box" style={{ marginTop: 15 }}>Follow-up questions explored: <strong>{followUpCount}</strong>.</div>}

    <section className="panel" style={{ marginTop: 15 }}><div className="panel-kicker"><ClipboardList size={12} style={{ display: "inline", marginRight: 5 }} /> YOUR SESSION TRANSCRIPT</div><h2 className="panel-title" style={{ marginBottom: 7 }}>Your answers, one by one.</h2><p className="panel-desc">This transcript is included in the completed report saved in the local SQLite database.</p>{turns.length ? <div className="turn-list">{turns.map((turn, index) => { const evaluation: Evaluation | null = turn.evaluation ?? null; return <article className="turn-card" key={`${index}-${turn.question?.question_id ?? "question"}`}><strong>Question {index + 1}: {questionText(turn.question) || "Interview question"}</strong><p><span className="turn-label">Your answer · </span>{turn.answer || "No answer recorded."}</p>{evaluation && <><p className="turn-evaluation"><span className="turn-label">Score · </span>{scoreLabel(number(evaluation.score))}</p><p><span className="turn-label">Feedback · </span>{displayText(evaluation.what_was_good || evaluation.what_could_improve || "See the performance breakdown for this answer.")}</p>{evaluation.learning_tip && <p><span className="turn-label">Tip · </span>{displayText(evaluation.learning_tip)}</p>}</>}</article>; })}</div> : <div className="empty-state"><p>No answer transcript was included in this report.</p></div>}</section>

    <div className="notice-box" style={{ marginTop: 15 }}><strong>Privacy reminder:</strong> Answer text is sent to the configured AI provider for evaluation. The active session is held in backend memory and may be lost after expiry or restart. Completed reports and transcripts are saved in the local SQLite database. This guest app has no accounts or per-user access controls; anyone who can reach a report URL may be able to view its data. Avoid confidential information.</div>
    <div style={{ display: "flex", justifyContent: "center", gap: 10, flexWrap: "wrap", marginTop: 23 }}><Link href="/practice" className="button button-primary">Practice again <ArrowRight size={15} /></Link></div>
  </>;
}
