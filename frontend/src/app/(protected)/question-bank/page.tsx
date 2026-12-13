"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { ArrowLeft, ArrowRight, BookOpen, Bookmark, Check, Search } from "lucide-react";
import { apiRequest } from "@/lib/api";

type Question = { question_id: string; text: string; category: string; difficulty: string; tags: string[]; interview_type: string; question_type: string; evaluation_criteria: string[] };
type BankResponse = { items: Question[]; total: number; total_available: number; counts_by_category: Record<string, number> };
const PAGE_SIZE = 50;
const types = ["All", "HR", "Technical", "Python", "Java", "JavaScript", "SQL", "Web Development", "Technical Web Development", "Cybersecurity", "Data Analytics", "General Software Engineering", "Fresher"];
const kinds = ["All", "theoretical", "practical", "scenario", "problem-solving"];
const storageKey = "interview-coach-question-bank-progress-v1";

export default function QuestionBankPage() {
  const [items, setItems] = useState<Question[]>([]);
  const [search, setSearch] = useState("");
  const [type, setType] = useState("All");
  const [difficulty, setDifficulty] = useState("All");
  const [kind, setKind] = useState("All");
  const [offset, setOffset] = useState(0);
  const [total, setTotal] = useState(0);
  const [totalAvailable, setTotalAvailable] = useState(0);
  const [counts, setCounts] = useState<Record<string, number>>({});
  const [bookmarks, setBookmarks] = useState<string[]>([]);
  const [completed, setCompleted] = useState<string[]>([]);
  const [progressLoaded, setProgressLoaded] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    try {
      const saved = JSON.parse(localStorage.getItem(storageKey) || "{}");
      setBookmarks(Array.isArray(saved.bookmarks) ? saved.bookmarks : []);
      setCompleted(Array.isArray(saved.completed) ? saved.completed : []);
    } catch { localStorage.removeItem(storageKey); }
    finally { setProgressLoaded(true); }
  }, []);
  useEffect(() => { if (progressLoaded) localStorage.setItem(storageKey, JSON.stringify({ bookmarks, completed })); }, [bookmarks, completed, progressLoaded]);

  useEffect(() => {
    let current = true;
    setLoading(true); setError("");
    const timer = setTimeout(() => {
      const params = new URLSearchParams({ offset: String(offset), limit: String(PAGE_SIZE) });
      if (search.trim()) params.set("search", search.trim());
      if (type !== "All") params.set("interview_type", type);
      if (difficulty !== "All") params.set("difficulty", difficulty);
      if (kind !== "All") params.set("question_type", kind);
      void apiRequest<BankResponse>(`/api/interviews/question-bank?${params}`).then(result => {
        if (!current) return;
        setItems(result.items); setTotal(result.total); setTotalAvailable(result.total_available); setCounts(result.counts_by_category);
      }).catch(reason => { if (current) setError(reason instanceof Error ? reason.message : "Unable to load the question bank."); }).finally(() => { if (current) setLoading(false); });
    }, 180);
    return () => { current = false; clearTimeout(timer); };
  }, [search, type, difficulty, kind, offset]);

  const page = Math.floor(offset / PAGE_SIZE) + 1;
  const pages = Math.max(1, Math.ceil(total / PAGE_SIZE));
  const totalBookmarked = useMemo(() => bookmarks.length, [bookmarks]);
  function toggle(setter: (updater: (previous: string[]) => string[]) => void, id: string) {
    setter(previous => previous.includes(id) ? previous.filter(value => value !== id) : [...previous, id]);
  }
  function updateFilter(setter: (value: string) => void, value: string) { setter(value); setOffset(0); }

  return <>
    <div className="page-heading"><div><div className="eyebrow"><BookOpen size={13} /> QUESTION BANK</div><h1>Practice questions by topic and level.</h1><p className="muted">Browse {totalAvailable.toLocaleString()} questions, save bookmarks, and track your own practice progress.</p></div><Link href="/practice" className="button button-primary">Start a practice session <ArrowRight size={14} /></Link></div>
    <section className="panel question-bank-tools" aria-label="Question filters">
      <label className="search-field"><Search size={16} /><span className="sr-only">Search questions</span><input placeholder="Search concepts, topics, or keywords" value={search} onChange={event => updateFilter(setSearch, event.target.value)} /></label>
      <label className="filter-label">Interview type<select className="select" value={type} onChange={event => updateFilter(setType, event.target.value)}>{types.map(option => <option key={option}>{option}</option>)}</select></label>
      <label className="filter-label">Difficulty<select className="select" value={difficulty} onChange={event => updateFilter(setDifficulty, event.target.value)}>{["All", "Easy", "Medium", "Hard"].map(option => <option key={option}>{option}</option>)}</select></label>
      <label className="filter-label">Question type<select className="select" value={kind} onChange={event => updateFilter(setKind, event.target.value)}>{kinds.map(option => <option key={option} value={option}>{option === "All" ? "All types" : option.replace("-", " ")}</option>)}</select></label>
    </section>
    <section className="notice-box" aria-label="Question bank totals"><strong>{totalAvailable.toLocaleString()} total questions · {total.toLocaleString()} match your filters · {totalBookmarked} bookmarked · {completed.length} marked complete</strong><div className="tag-list">{Object.entries(counts).map(([category, count]) => <span key={category}>{category}: {count}</span>)}</div></section>
    {error && <div className="error-notice" role="alert">The question bank could not be loaded. {error}</div>}
    {loading && <div className="dashboard-skeleton" aria-label="Loading question bank" />}
    {!loading && !error && <>
      <p className="muted small-copy" aria-live="polite">Showing {total ? offset + 1 : 0}–{Math.min(offset + PAGE_SIZE, total)} of {total} matching questions</p>
      {items.length ? <div className="question-bank-grid">{items.map(item => <article className="panel bank-card" key={item.question_id}>
        <div className="bank-card-top"><span className="question-badge">{item.interview_type}</span><span className="difficulty-chip">{item.difficulty}</span></div>
        <h2>{item.text}</h2><p>{item.category} · {item.question_type.replace("-", " ")}</p>
        <div className="tag-list">{item.tags.map(tag => <span key={tag}>{tag}</span>)}</div>
        <details><summary>Evaluation criteria</summary><ul>{item.evaluation_criteria.map(criteria => <li key={criteria}>{criteria}</li>)}</ul></details>
        <div className="button-row"><button className="button button-secondary" type="button" aria-pressed={bookmarks.includes(item.question_id)} onClick={() => toggle(setBookmarks, item.question_id)}><Bookmark size={14} /> {bookmarks.includes(item.question_id) ? "Bookmarked" : "Bookmark"}</button><button className="button button-secondary" type="button" aria-pressed={completed.includes(item.question_id)} onClick={() => toggle(setCompleted, item.question_id)}><Check size={14} /> {completed.includes(item.question_id) ? "Completed" : "Mark complete"}</button></div>
      </article>)}</div> : <div className="panel empty-state"><h3>{total ? "No questions on this page" : "No matching questions"}</h3><p>Try a broader search or reset one of the filters.</p></div>}
      {pages > 1 && <nav className="button-row" aria-label="Question bank pagination"><button className="button button-secondary" disabled={page <= 1} onClick={() => setOffset(Math.max(0, offset - PAGE_SIZE))}><ArrowLeft size={14} /> Previous</button><span className="muted">Page {page} of {pages}</span><button className="button button-secondary" disabled={page >= pages} onClick={() => setOffset(offset + PAGE_SIZE)}>Next <ArrowRight size={14} /></button></nav>}
    </>}
  </>;
}
