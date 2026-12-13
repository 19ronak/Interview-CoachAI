"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, BookOpen } from "lucide-react";
import { apiRequest } from "@/lib/api";

type RoadmapStep = { title: string; reason: string; status: string };
type Roadmap = { steps: RoadmapStep[]; based_on_sessions: number; honest_empty_state?: boolean };
export default function LearningPage() {
  const [roadmap, setRoadmap] = useState<Roadmap | null>(null);
  const [error, setError] = useState("");
  useEffect(() => { void apiRequest<Roadmap>("/api/learning/roadmap").then(setRoadmap).catch(reason => setError(reason instanceof Error ? reason.message : "Unable to load the roadmap.")); }, []);
  return <section className="page-stack"><div className="page-heading"><div><p className="eyebrow"><BookOpen size={13} /> LEARNING ROADMAP</p><h1>Choose a useful next topic.</h1><p className="muted">Recommendations are based on available completed interview reports. The roadmap does not track course completion.</p></div></div>{!roadmap && !error && <div className="dashboard-skeleton" aria-label="Loading roadmap" />}{error && <div className="error-notice" role="alert">The roadmap could not be loaded. {error}</div>}{roadmap && <>{roadmap.honest_empty_state && <div className="notice-box" role="status">Your roadmap is not personalized yet. Complete an interview to create recommendations from your recorded feedback.</div>}<div className="roadmap-list">{roadmap.steps.map((step, index) => <article className="card roadmap-step" key={`${step.title}-${index}`}><span className="step-number">{index + 1}</span><div><h2>{step.title}</h2><p>{step.reason}</p><span className="status-chip">{step.status.replaceAll("_", " ")}</span></div></article>)}</div><p className="muted small-copy">Based on {roadmap.based_on_sessions} completed session{roadmap.based_on_sessions === 1 ? "" : "s"}.</p>{roadmap.honest_empty_state && <Link href="/practice" className="button button-primary">Start practice <ArrowRight size={14} /></Link>}</>}</section>;
}
