"use client";

import { FormEvent, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { ArrowRight, Lightbulb, MessageSquareText } from "lucide-react";
import { apiRequest, displayText, questionText } from "@/lib/api";
import { ErrorNotice, ErrorState, Loading } from "@/components/ui";
import type { AnswerResponse, Evaluation, SessionDetail } from "@/types/interview";

const dimensions = ["accuracy", "relevance", "clarity", "completeness", "technical_understanding", "communication", "confidence", "structure"] as const;
const scoreValue = (value: unknown) => { const n = Number(value); return Number.isFinite(n) ? n : null; };
const dimensionNames: Record<(typeof dimensions)[number], string> = { accuracy: "Accuracy", relevance: "Relevance", clarity: "Clarity", completeness: "Completeness", technical_understanding: "Technical understanding", communication: "Communication", confidence: "Confidence", structure: "Structure" };

function Feedback({ evaluation }: { evaluation: Evaluation }) {
  const dimensionScores = dimensions.map(key => [key, evaluation[key]] as const).filter(([, value]) => scoreValue(value) !== null);
  const score = scoreValue(evaluation.score);
  const followUps = [...(Array.isArray(evaluation.follow_up_questions) ? evaluation.follow_up_questions : []), ...(evaluation.follow_up_question ? [evaluation.follow_up_question] : [])];
  return <section className="panel feedback-panel"><div className="panel-kicker">A LITTLE REFLECTION</div><div className="score-row"><div><h2 className="panel-title">Here’s what stood out.</h2><p className="panel-desc" style={{ margin: 0 }}>Each score includes what it measures and the evidence behind it.</p></div><div className="score-circle" aria-label={`Score ${score ?? "not available"} out of 10`}>{score ?? "—"}<span style={{ fontSize: 9, marginLeft: 2 }}>/10</span></div></div>
    {!evaluation.ai_used && <div className="evaluation-limited" role="status"><strong>AI evaluation was unavailable for this answer.</strong><span>These are rough local practice estimates, not a judgment of factual accuracy. Check the backend terminal and AI provider settings; submit a new answer after the AI connection is working for a question-specific sample answer.</span></div>}
    {dimensionScores.length > 0 && <div className="feedback-grid">{dimensionScores.map(([key, value]) => <div className="feedback-score" key={key}><span>{dimensionNames[key]}</span><strong>{scoreValue(value)}<small> / 10</small></strong><p>{evaluation.dimension_feedback?.[key] || "This score reflects how this part of your answer came across."}</p></div>)}</div>}
    <div className="feedback-columns"><div className="feedback-card"><h3>What went well</h3><p>{displayText(evaluation.what_was_good || "You made a useful start. Keep building on the clearest part of your answer.")}</p></div><div className="feedback-card"><h3>One thing to strengthen</h3><p>{displayText(evaluation.what_could_improve || "Try adding a specific example or outcome to make the answer even more memorable.")}</p></div></div>
    {evaluation.learning_tip && <div className="learning-tip"><strong><Lightbulb size={13} style={{ display: "inline", marginRight: 5 }} />A tip to keep</strong><p>{displayText(evaluation.learning_tip)}</p></div>}
    {followUps.length > 0 && <div className="notice-box" style={{ marginTop: 12 }}><strong>Try thinking about this next</strong><ul className="list-clean">{followUps.map((item, index) => <li key={index}>{item}</li>)}</ul></div>}
    {evaluation.ideal_answer && <details className={`sample-answer-details ${evaluation.sample_answer_available ? "is-available" : "is-unavailable"}`}><summary>{evaluation.sample_answer_available ? "See a strong sample answer for this question" : "Question-specific sample answer unavailable"}</summary><p>{displayText(evaluation.ideal_answer)}</p></details>}
  </section>;
}

export default function InterviewPage() {
  const { id: rawId } = useParams<{ id: string }>();
  const id = String(rawId);
  const draftKey = `interview-answer-draft:${id}`;
  const router = useRouter();
  const [detail, setDetail] = useState<SessionDetail | null>(null);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [requestId, setRequestId] = useState("");
  const [evaluation, setEvaluation] = useState<Evaluation | null>(null);
  const [answered, setAnswered] = useState(0);
  const [busy, setBusy] = useState(false);
  const [ending, setEnding] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [loadError, setLoadError] = useState("");
  const submitting = useRef(false);

  const load = useCallback(async () => {
    setLoading(true);
    setLoadError("");
    try {
      const result = await apiRequest<SessionDetail>(`/api/interviews/${encodeURIComponent(id)}`);
      setDetail(result);
      setAnswered(result.questions_answered ?? 0);
      const current = questionText(result.current_question);
      setQuestion(current);
      try {
        const raw = sessionStorage.getItem(draftKey);
        if (raw) {
          const draft = JSON.parse(raw) as { answer?: string; requestId?: string };
          const lastTurn = result.turns?.[result.turns.length - 1];
          if (lastTurn && draft.answer && lastTurn.answer === draft.answer) {
            setEvaluation(lastTurn.evaluation ?? null);
            sessionStorage.removeItem(draftKey);
          } else if (draft.answer) {
            setAnswer(draft.answer);
            setRequestId(draft.requestId || "");
          }
        }
      } catch { try { sessionStorage.removeItem(draftKey); } catch { /* Continue with the current session view. */ } }
      if (result.status?.toLowerCase() === "completed") router.replace(`/report/${encodeURIComponent(id)}`);
      else if (!current) setLoadError("This session no longer has an active question. It may have expired or the backend may have restarted; start a fresh practice session.");
    } catch (reason) {
      setLoadError(reason instanceof Error ? reason.message : "Unable to open this interview session. It may have expired or the backend may have restarted.");
    } finally { setLoading(false); }
  }, [id, router, draftKey]);
  useEffect(() => { void load(); }, [load]);
  const progress = useMemo(() => Math.min(100, Math.round((answered / Math.max(1, detail?.max_questions ?? 5)) * 100)), [answered, detail]);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!answer.trim() || busy || submitting.current) return;
    submitting.current = true;
    setBusy(true); setError("");
    const submissionId = requestId || crypto.randomUUID();
    setRequestId(submissionId);
    try { sessionStorage.setItem(draftKey, JSON.stringify({ answer: answer.trim(), requestId: submissionId })); } catch { /* The answer and request ID remain in component state for retry. */ }
    try {
      const result = await apiRequest<AnswerResponse>(`/api/interviews/${encodeURIComponent(id)}/answer`, { method: "POST", body: JSON.stringify({ answer: answer.trim(), request_id: submissionId }) }, Number(process.env.NEXT_PUBLIC_INTERVIEW_REQUEST_TIMEOUT_MS || 420_000));
      if (!result.success) throw new Error(result.error || "Your answer wasn’t submitted. Please try again.");
      try { sessionStorage.removeItem(draftKey); } catch { /* The successful response is still authoritative. */ }
      setRequestId("");
      setAnswered(value => value + 1);
      if (result.finished) { router.push(`/report/${encodeURIComponent(id)}`); return; }
      setQuestion(questionText(result.next_question));
      setEvaluation(result.evaluation ?? null);
      setAnswer("");
    } catch (reason) { setError(reason instanceof Error ? `${reason.message} Your answer is saved in this tab; retrying will not create a duplicate evaluation.` : "Could not submit your answer. Your answer is saved in this tab for a retry."); }
    finally { setBusy(false); submitting.current = false; }
  }

  async function endSession() {
    if (ending) return;
    setEnding(true); setError("");
    try {
      await apiRequest<Record<string, unknown>>(`/api/interviews/${encodeURIComponent(id)}/end`, { method: "POST" });
      router.push(`/report/${encodeURIComponent(id)}`);
    } catch (reason) { setError(reason instanceof Error ? reason.message : "Unable to finish this session."); setEnding(false); }
  }

  if (loading) return <Loading label="Getting your practice ready…" />;
  if (loadError) return <><div className="page-heading"><div><div className="eyebrow">PRACTICE SESSION</div><h1>Let’s get you back to practice.</h1><p className="muted">Answer text is sent to the configured AI provider for evaluation. Active session data is held in backend memory and may be lost after expiry or restart. Completed reports and transcripts are saved in the local SQLite database. This guest app has no accounts or per-user access controls; anyone who can reach a session URL may be able to view its data. Avoid confidential information.</p></div><Link className="button button-primary" href="/practice">Start fresh <ArrowRight size={15} /></Link></div><ErrorState message={loadError} onRetry={() => void load()} /></>;
  if (!detail) return <ErrorState message="This interview session could not be found. Start a new practice session to continue." onRetry={() => void load()} />;

  const questionNumber = Math.min(answered + 1, detail.max_questions);
  const noNextQuestion = !question && Boolean(evaluation);
  return <>
    <div className="page-heading"><div><div className="eyebrow"><MessageSquareText size={13} /> IN THIS MOMENT</div><h1>One question at a time.</h1><p className="muted">{detail.interview_type} · {detail.difficulty} · Take the space you need to find your words.</p></div><button className="button button-secondary" disabled={ending} onClick={() => void endSession()}>{ending ? "Wrapping up…" : "Finish practice"}</button></div>
    <div className="notice-box session-privacy"><strong>Privacy note:</strong> Answer text is sent to the configured AI provider for evaluation. Active session data is held in backend memory and may be lost after expiry or restart. Completed reports and transcripts are saved in the local SQLite database. This guest app has no accounts or per-user access controls; anyone who can reach a session URL may be able to view its data. Avoid confidential information.</div>
    <div className="progress-wrap"><div className="progress-label"><span>QUESTION {questionNumber} OF {detail.max_questions}</span><span>{progress}% COMPLETE</span></div><div className="progress-track"><div style={{ width: `${progress}%` }} /></div></div>
    {!evaluation && question ? <div className="interview-grid"><section className="panel question-panel"><div className="question-top"><span className="question-badge"><MessageSquareText size={12} style={{ display: "inline", marginRight: 5, verticalAlign: "-2px" }} />YOUR QUESTION</span><span className="difficulty-chip">{detail.difficulty}</span></div><h2 className="question-text">{question}</h2><p className="answer-hint">Take a breath, organize your thoughts, and answer in your own words.</p><form onSubmit={submit}><div className="field"><label htmlFor="answer">Your answer</label><textarea className="textarea" id="answer" rows={7} placeholder="Start wherever feels natural…" value={answer} onChange={event => setAnswer(event.target.value)} disabled={busy} /></div>{busy && <p role="status" className="muted">Submitting your complete answer for AI evaluation. Longer responses may take more time; your draft is retained locally until the evaluation succeeds.</p>}{error && <ErrorNotice>{error}</ErrorNotice>}<div className="answer-bottom"><span>{answer.length.toLocaleString()} characters · sent to the configured AI provider for evaluation</span><button className="button button-primary" disabled={busy || !answer.trim()}>{busy ? <><span className="spinner" /> Evaluating answer…</> : <>{requestId ? "Retry same answer" : "Send my answer"} <ArrowRight size={15} /></>}</button></div></form></section>
      <aside className="panel tip-card"><div className="panel-kicker">A FRIENDLY REMINDER</div><h3>Build a clear answer.</h3><div className="tip-step"><span>01</span><div><strong>Start with your point</strong><small>Give your listener a simple headline.</small></div></div><div className="tip-step"><span>02</span><div><strong>Add a little context</strong><small>Explain what you did and why.</small></div></div><div className="tip-step"><span>03</span><div><strong>Share the outcome</strong><small>Let the result bring your story to life.</small></div></div><div className="tip-callout">No timer, no perfect answer. This is a space to learn.</div></aside></div> : evaluation ? <><Feedback evaluation={evaluation} /><div className="feedback-actions">{noNextQuestion ? <button className="button button-primary" disabled={ending} onClick={() => void endSession()}>{ending ? "Finishing…" : "Finish and see my report"} <ArrowRight size={15} /></button> : <button className="button button-primary" onClick={() => setEvaluation(null)}>On to the next question <ArrowRight size={15} /></button>}</div>{error && <ErrorNotice>{error}</ErrorNotice>}</> : <ErrorState message="There isn’t another question in this session. Finish to see your report." onRetry={() => void load()} />}
  </>;
}
