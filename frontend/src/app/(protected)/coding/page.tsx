"use client";

import { useState } from "react";
import { Code2, ShieldCheck } from "lucide-react";
import { apiRequest, displayText } from "@/lib/api";

type ReviewResult = { review?: Record<string, unknown>; execution_available?: boolean; notice?: string };

function ReviewValue({ field, value }: { field: string; value: unknown }) {
  if (field === "corrected_implementation" && typeof value === "string") {
    return value ? <pre className="analysis-code"><code>{value}</code></pre> : <p>No code correction was needed.</p>;
  }
  if (Array.isArray(value)) {
    return value.length ? (
      <ul className="analysis-list">
        {value.map((item, index) => <li key={`${field}-${index}`}>{displayText(item)}</li>)}
      </ul>
    ) : <p>None identified.</p>;
  }
  return <p>{displayText(value)}</p>;
}

export default function CodingPage() {
  const [problem, setProblem] = useState("");
  const [language, setLanguage] = useState("Python");
  const [code, setCode] = useState("");
  const [result, setResult] = useState<ReviewResult | null>(null);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");

  async function review() {
    if (!problem.trim() || !code.trim() || busy) return;
    setBusy(true);
    setMessage("");
    setResult(null);
    try {
      setResult(await apiRequest<ReviewResult>(
        "/api/coding/review",
        { method: "POST", body: JSON.stringify({ problem: problem.trim(), language, code }) },
        Number(process.env.NEXT_PUBLIC_AI_REQUEST_TIMEOUT_MS || 420_000),
      ));
    } catch (error) {
      setMessage(error instanceof Error
        ? `${error.message} Your problem and solution remain in this form; retry when ready.`
        : "Review failed. Your problem and solution remain in this form.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="page-stack">
      <div className="page-heading">
        <div>
          <p className="eyebrow"><Code2 size={13} /> CODING PRACTICE</p>
          <h1>Review how you approached a problem.</h1>
          <p className="muted">Submit a problem statement and your solution for static feedback on correctness risks, edge cases, complexity, readability, and explanation.</p>
        </div>
      </div>
      <div className="coding-workspace-grid">
        <section className="panel coding-editor-panel">
          <div className="coding-panel-header">
            <div><span className="coding-editor-title">Solution review</span><small>Static analysis · no code execution</small></div>
            <label className="coding-language">Language
              <select required aria-label="Programming language" value={language} onChange={event => setLanguage(event.target.value)}>
                <option>Python</option><option>JavaScript</option><option>Java</option><option>SQL</option><option>C++</option>
              </select>
            </label>
          </div>
          <label className="field-label" htmlFor="coding-problem">Problem and constraints
            <textarea id="coding-problem" rows={5} required minLength={10} maxLength={20000} value={problem} onChange={event => setProblem(event.target.value)} placeholder="Describe the problem, inputs, outputs, and constraints…" />
            <small className="field-help">Include input sizes, constraints and required output. Maximum 20,000 characters.</small>
          </label>
          <label className="field-label" htmlFor="coding-solution">Your solution
            <textarea id="coding-solution" className="code-input" rows={14} required maxLength={30000} spellCheck={false} value={code} onChange={event => setCode(event.target.value)} placeholder="Paste your solution for review…" />
            <small className="field-help">Maximum 30,000 characters. Remove secrets and personal data before submitting.</small>
          </label>
          <div className="coding-submit-row">
            <button className="button button-primary" type="button" disabled={busy || problem.trim().length < 10 || !code.trim()} onClick={() => void review()}>
              {busy ? <><span className="spinner" /> Reviewing solution…</> : "Review solution"}
            </button>
            <span>Code is sent to the configured AI provider for review.</span>
          </div>
          {message && <p className="error-notice" role="alert">{message}</p>}
        </section>
        <aside className="panel coding-safety-panel">
          <div className="panel-kicker"><ShieldCheck size={13} /> HOW THIS REVIEW WORKS</div>
          <h2 className="panel-title">Feedback, not a test runner.</h2>
          <p className="panel-desc">The review examines the code and problem text you provide. The application does not execute submitted code, run test cases, or verify an output against a live runtime.</p>
          <div className="coding-review-points">
            <span>Correctness risks</span><span>Edge cases</span><span>Time and space complexity</span><span>Readability and explanation</span><span>Alternative approaches</span>
          </div>
        </aside>
      </div>
      {result && (
        <section className="panel coding-results" aria-live="polite">
          <div className="panel-kicker">STATIC AI FEEDBACK</div>
          <h2 className="panel-title">{displayText(result.review?.overall_verdict || "Review results")}</h2>
          {result.notice && <p className="panel-desc">{result.notice}</p>}
          <div className="analysis-grid">
            {Object.entries(result.review ?? {}).filter(([key]) => key !== "overall_verdict").map(([key, value]) => (
              <article className={`analysis-item${key === "corrected_implementation" ? " analysis-item-code" : ""}`} key={key}>
                <h3>{key.replaceAll("_", " ")}</h3>
                <ReviewValue field={key} value={value} />
              </article>
            ))}
          </div>
        </section>
      )}
    </section>
  );
}
