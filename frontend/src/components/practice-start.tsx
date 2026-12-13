"use client";

import { FormEvent, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowLeft, ArrowRight, Check, Clock3, MessageSquare, ShieldCheck } from "lucide-react";
import { apiRequest } from "@/lib/api";
import { ErrorNotice } from "@/components/ui";
import type { Difficulty, InterviewType, StartResponse } from "@/types/interview";

const tracks: { name: InterviewType; description: string }[] = [
  { name: "HR", description: "Communication, motivation, and workplace topics" },
  { name: "Technical", description: "General software and technical concepts" },
  { name: "Python", description: "Python language and programming concepts" },
  { name: "Java", description: "Java language and object-oriented concepts" },
  { name: "JavaScript", description: "JavaScript, browser and Node.js concepts" },
  { name: "SQL", description: "Queries, data, and relational database concepts" },
  { name: "Web Development", description: "Frontend, backend, and web fundamentals" },
  { name: "Technical Web Development", description: "Production web engineering, security, APIs, and performance" },
  { name: "Cybersecurity", description: "Security concepts and common practices" },
  { name: "Data Analytics", description: "Statistics, dashboards, and data workflows" },
  { name: "General Software Engineering", description: "Design, testing, delivery, and architecture" },
  { name: "Fresher", description: "Entry-level and foundational questions" },
];
const setupKey = "interview-coach-interview-setup-v1";
type Setup = { type: InterviewType | null; difficulty: Difficulty | null; count: number | null };
const emptySetup: Setup = { type: null, difficulty: null, count: null };

export default function PracticeStart() {
  const router = useRouter();
  const [step, setStep] = useState<1 | 2 | 3>(1);
  const [selection, setSelection] = useState<Setup>(emptySetup);
  const [setupLoaded, setSetupLoaded] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    try {
      const saved = JSON.parse(sessionStorage.getItem(setupKey) || "null");
      if (saved && (saved.type === null || tracks.some(track => track.name === saved.type)) && (saved.difficulty === null || ["Easy", "Medium", "Hard"].includes(saved.difficulty)) && (saved.count === null || (Number.isInteger(saved.count) && saved.count >= 1))) setSelection(saved);
    } catch { try { sessionStorage.removeItem(setupKey); } catch { /* Continue with in-memory setup state. */ } }
    finally { setSetupLoaded(true); }
  }, []);
  useEffect(() => { if (setupLoaded) try { sessionStorage.setItem(setupKey, JSON.stringify(selection)); } catch { /* Setup selections remain available in memory. */ } }, [selection, setupLoaded]);

  function update(values: Partial<Setup>) { setSelection(previous => ({ ...previous, ...values })); }
  function continueToSettings() { if (selection.type) setStep(2); }
  function continueToReview() { if (selection.type && selection.difficulty && selection.count) setStep(3); }

  async function start(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selection.type || !selection.difficulty || !selection.count || busy) return;
    setBusy(true); setError("");
    try {
      const data = await apiRequest<StartResponse>("/api/interviews/start", {
        method: "POST",
        body: JSON.stringify({ interview_type: selection.type, difficulty: selection.difficulty, max_questions: selection.count }),
      });
      if (!data.session_id) throw new Error("The interview started, but the response did not include a session ID.");
      try { sessionStorage.removeItem(setupKey); } catch { /* Navigation can proceed without session storage. */ }
      router.push(`/interview/${encodeURIComponent(data.session_id)}`);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Could not start this interview. Please try again.");
      setBusy(false);
    }
  }

  return <section id="practice-setup" className="practice-builder" aria-labelledby="practice-title">
    <div className="practice-builder-heading"><div><p className="eyebrow">PRACTICE INTERVIEW</p><h2 id="practice-title">Set up a focused practice session.</h2><p>Choose a supported track, set the challenge and length, then review before starting.</p></div><div className="practice-builder-meta"><span><Clock3 size={15} /> Text-based · no timer</span><span><ShieldCheck size={15} /> Guest session</span></div></div>
    <div className="setup-progress" aria-label={`Step ${step} of 3`}><span className={step >= 1 ? "is-current" : ""}>1 <b>Choose a focus</b></span><i /><span className={step >= 2 ? "is-current" : ""}>2 <b>Set your pace</b></span><i /><span className={step >= 3 ? "is-current" : ""}>3 <b>Review</b></span></div>
    <form className="practice-form" onSubmit={start}>
      {step === 1 && <div className="track-step"><div className="track-step-heading"><h3>What would you like to work on?</h3><p>Select one interview category to continue.</p></div><div className="track-grid" role="radiogroup" aria-label="Interview focus">{tracks.map(track => <button key={track.name} className={`track-option ${selection.type === track.name ? "is-selected" : ""}`} type="button" role="radio" aria-checked={selection.type === track.name} onClick={() => update({ type: track.name })}><span className="track-radio" aria-hidden="true">{selection.type === track.name && <Check size={12} />}</span><span><strong>{track.name}</strong><small>{track.description}</small></span></button>)}</div><div className="practice-guidance"><MessageSquare size={16} /><p><strong>Text-based practice.</strong> Choose a track from the curated bank, then configure the interview before it starts.</p></div><div className="practice-form-actions"><span className="practice-step-note">Step 1 of 3</span><button className="button button-primary" type="button" disabled={!selection.type} onClick={continueToSettings}>Continue <ArrowRight size={16} /></button></div></div>}
      {step === 2 && <div className="preferences-step"><div className="preferences-heading"><button className="text-button" type="button" onClick={() => setStep(1)}><ArrowLeft size={15} /> Change focus</button><h3>Choose difficulty and question count.</h3><p>Your focus: <strong>{selection.type}</strong>. Make an explicit selection for both settings.</p></div><div className="preference-columns"><fieldset className="preference-fieldset"><legend>Difficulty</legend><div className="difficulty-options" role="group" aria-label="Difficulty level">{(["Easy", "Medium", "Hard"] as Difficulty[]).map(level => <button type="button" aria-pressed={selection.difficulty === level} onClick={() => update({ difficulty: level })} className={`difficulty-option ${selection.difficulty === level ? "selected" : ""}`} key={level}><span className={`difficulty-dot ${level.toLowerCase()}`} />{level}</button>)}</div><p className="field-help">Choose how challenging you want the questions to feel.</p></fieldset><fieldset className="preference-fieldset"><legend>Number of questions</legend><div className="difficulty-options" role="group" aria-label="Common question counts">{[5, 10, 15, 20].map(count => <button type="button" aria-pressed={selection.count === count} onClick={() => update({ count })} className={`difficulty-option ${selection.count === count ? "selected" : ""}`} key={count}>{count} questions</button>)}</div><label className="field-label custom-question-count">Custom count<input type="number" min={1} step={1} inputMode="numeric" value={selection.count && ![5, 10, 15, 20].includes(selection.count) ? selection.count : ""} onChange={event => { const value = event.target.valueAsNumber; update({ count: Number.isInteger(value) && value > 0 ? value : null }); }} placeholder="Enter a question count" /></label><p className="field-help">The server validates the configured maximum; you can finish the session early at any time.</p></fieldset></div><div className="practice-form-actions"><span className="practice-step-note">Step 2 of 3</span><button className="button button-primary" type="button" disabled={!selection.difficulty || !selection.count} onClick={continueToReview}>Review setup <ArrowRight size={16} /></button></div></div>}
      {step === 3 && <div className="preferences-step"><div className="preferences-heading"><button className="text-button" type="button" onClick={() => setStep(2)}><ArrowLeft size={15} /> Edit settings</button><h3>Review your practice setup.</h3><p>Confirm the settings below before an interview session is created.</p></div><dl className="notice-box"><div><dt>Interview category</dt><dd><strong>{selection.type}</strong></dd></div><div><dt>Difficulty</dt><dd><strong>{selection.difficulty}</strong></dd></div><div><dt>Question count</dt><dd><strong>{selection.count}</strong></dd></div><div><dt>Interview mode</dt><dd><strong>Text-based</strong></dd></div></dl>{error && <ErrorNotice>{error}</ErrorNotice>}<div className="practice-form-actions"><span className="practice-step-note">Step 3 of 3</span><button className="button button-primary" disabled={busy || !selection.type || !selection.difficulty || !selection.count}>{busy ? <><span className="spinner" /> Starting interview…</> : <>Confirm and start interview <ArrowRight size={16} /></>}</button></div><p className="practice-data-note">Your answers are sent to the configured AI provider for evaluation. Completed reports are saved in the backend database.</p></div>}
    </form>
  </section>;
}
