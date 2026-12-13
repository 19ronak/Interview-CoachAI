"use client";

import Image from "next/image";
import Link from "next/link";
import { useEffect, useState } from "react";
import { ArrowRight, BookOpen, Check, Code2, Menu, MessageSquare, Moon, Sun, X } from "lucide-react";

const features = [
  { icon: MessageSquare, title: "AI mock interviews", body: "Practice a focused text interview and receive answer-specific feedback when your provider is configured.", href: "/practice", link: "Set up practice" },
  { icon: Code2, title: "Static solution review", body: "Get structured feedback on correctness risks, edge cases, complexity and code quality. Submitted code is never executed.", href: "/coding", link: "Review a solution" },
  { icon: BookOpen, title: "Question bank", body: "Search a large curated bank by track, difficulty and question type. Save bookmarks and mark your progress locally.", href: "/question-bank", link: "Browse questions" },
];

export default function LandingPage() {
  const [menuOpen, setMenuOpen] = useState(false);
  const [dark, setDark] = useState(false);
  useEffect(() => {
    try {
      const selected = window.localStorage.getItem("interview-coach-theme") === "dark" ? "dark" : "light";
      document.documentElement.dataset.theme = selected;
      setDark(selected === "dark");
    } catch { /* Theme persistence is optional. */ }
  }, []);
  function toggleTheme() {
    const next = dark ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    try { window.localStorage.setItem("interview-coach-theme", next); } catch { /* Theme still changes for this page. */ }
    setDark(next === "dark");
  }
  const closeMenu = () => setMenuOpen(false);
  return <main className="public-site">
    <header className="public-header"><div className="public-header-inner">
      <Link className="public-brand" href="/" aria-label="Interview Coach AI home"><span className="public-brand-mark">IC</span><span>Interview Coach <small>AI</small></span></Link>
      <button className="mobile-menu-toggle" type="button" aria-label={menuOpen ? "Close navigation" : "Open navigation"} aria-expanded={menuOpen} aria-controls="public-navigation" onClick={() => setMenuOpen(value => !value)}>{menuOpen ? <X size={20} /> : <Menu size={20} />}</button>
      <nav id="public-navigation" className={menuOpen ? "public-nav is-open" : "public-nav"} aria-label="Public navigation">
        <a href="#how-it-works" onClick={closeMenu}>How it works</a><a href="#features" onClick={closeMenu}>Features</a><Link href="/question-bank" onClick={closeMenu}>Question bank</Link>
        <button className="public-theme-toggle" type="button" onClick={toggleTheme} aria-label={`Switch to ${dark ? "light" : "dark"} mode`}>{dark ? <Sun size={16} /> : <Moon size={16} />}<span>{dark ? "Light" : "Dark"}</span></button>
        <Link className="public-nav-workspace" href="/practice" onClick={closeMenu}>Start practicing <ArrowRight size={15} /></Link>
      </nav>
    </div></header>

    <section className="public-hero" id="product"><div className="public-hero-inner">
      <div className="hero-copy"><p className="public-eyebrow"><span className="eyebrow-rule" />Interview practice, made deliberate</p>
        <h1>Prepare smarter. <em>Interview better.</em></h1>
        <p className="hero-lede">Practice real-world interview questions, strengthen your technical answers, review your solutions and learn from AI-powered feedback.</p>
        <div className="hero-actions"><Link className="button button-primary" href="/practice">Start practicing <ArrowRight size={16} /></Link><Link className="button button-secondary" href="/question-bank">Explore question bank <BookOpen size={15} /></Link></div>
        <div className="hero-assurances"><span><Check size={15} /> No account required</span><span><Check size={15} /> Configure before you start</span><span><Check size={15} /> Text-based practice</span></div>
        <p className="hero-caveat">AI feedback requires a server-side provider configuration. This guest installation has no account-level data separation; avoid confidential information.</p>
      </div>
      <figure className="landing-art"><div className="landing-art-frame"><Image src="/images/interview-workspace.webp" alt="Illustration of a calm interview-practice workspace with an open laptop and notebook" width={1600} height={900} priority sizes="(max-width: 900px) 100vw, 54vw" /></div><figcaption>Original workspace illustration · not a screenshot of a live session</figcaption></figure>
    </div><div className="hero-bottom-line"><span>CHOOSE A TRACK · PRACTICE · REVIEW</span><span>Interview preparation, built around practice</span></div></section>

    <section className="section workflow-section" id="how-it-works"><div className="section-heading-block"><p className="public-eyebrow">A guided, transparent flow</p><h2>Know what happens before the first question.</h2><p>Select your category, difficulty and question count. Review the setup, then start when you are ready.</p></div>
      <ol className="workflow-list"><li className="workflow-step"><div className="workflow-number">01</div><div className="workflow-icon"><BookOpen size={19} /></div><div className="workflow-copy"><h3>Choose a category</h3><p>Pick HR, Python, Java, JavaScript, SQL, web development, cybersecurity, analytics or software engineering.</p></div><span className="workflow-connector" aria-hidden="true" /></li><li className="workflow-step"><div className="workflow-number">02</div><div className="workflow-icon"><Check size={19} /></div><div className="workflow-copy"><h3>Set your pace</h3><p>Choose difficulty and a common or custom question count. Selections stay in place while you review.</p></div><span className="workflow-connector" aria-hidden="true" /></li><li className="workflow-step"><div className="workflow-number">03</div><div className="workflow-icon"><MessageSquare size={19} /></div><div className="workflow-copy"><h3>Answer thoughtfully</h3><p>Submit one response at a time. Drafts are retained if an evaluation request fails.</p></div><span className="workflow-connector" aria-hidden="true" /></li><li className="workflow-step"><div className="workflow-number">04</div><div className="workflow-icon"><Code2 size={19} /></div><div className="workflow-copy"><h3>Review and improve</h3><p>Read feedback and a question-specific sample answer, then continue or view your report.</p></div></li></ol>
    </section>

    <section className="section feature-section" id="features"><div className="section-heading-block"><p className="public-eyebrow">Tools for interview preparation</p><h2>Practice, review and keep your progress grounded in real activity.</h2><p>Reports and analytics use completed sessions saved by this installation. New workspaces show honest empty states.</p></div>
      <div className="feature-showcase">{features.map(({ icon: Icon, title, body, href, link }, index) => <article className={`feature-panel feature-panel-${index + 1}`} key={title}><div className="feature-panel-top"><span className="feature-icon-box"><Icon size={20} /></span><span className="feature-eyebrow">{index === 0 ? "PRACTICE" : index === 1 ? "CODE REVIEW" : "QUESTION BANK"}</span></div><h3>{title}</h3><p>{body}</p><Link className="feature-link" href={href}>{link} <ArrowRight size={14} /></Link></article>)}</div>
    </section>

    <section className="section category-section"><div className="category-highlight"><div><p className="public-eyebrow">Designed around learning</p><h2>Build stronger answers, one question at a time.</h2><p>AI evaluation is available when the configured provider responds with valid feedback. If it fails, the session does not advance and your submitted draft remains available to retry.</p><Link className="text-link" href="/practice">Configure an interview <ArrowRight size={14} /></Link></div><div className="category-list"><span>HR and behavioral</span><span>Python, Java and JavaScript</span><span>SQL and databases</span><span>Web development and security</span><span>Data analytics and software engineering</span></div></div></section>

    <section className="privacy-band" id="privacy"><div><p className="public-eyebrow">Data and privacy</p><h2>Know where your practice data lives.</h2><p>Active sessions are held temporarily in backend memory. Completed reports, transcripts and profile preferences are stored in the local SQLite database. Answers are sent to the configured AI provider for evaluation. This guest installation has no user accounts or per-user data isolation.</p></div><Link className="text-link" href="/settings">Review settings <ArrowRight size={15} /></Link></section>

    <section className="final-cta"><div><p className="public-eyebrow">Start when you are ready</p><h2>Your next interview deserves deliberate practice.</h2><p>Choose a track, review the settings and begin with the first question.</p></div><Link className="button button-primary" href="/practice">Set up a practice session <ArrowRight size={16} /></Link></section>
    <footer className="public-footer"><div className="public-footer-main"><Link className="public-brand" href="/" aria-label="Interview Coach AI home"><span className="public-brand-mark">IC</span><span>Interview Coach <small>AI</small></span></Link><p>A focused workspace for interview practice and structured feedback.</p></div><nav aria-label="Footer links"><a href="#features">Features</a><a href="#how-it-works">How it works</a><a href="#privacy">Privacy notes</a><Link href="/dashboard">Open workspace</Link></nav><p className="public-footer-note">Guest installation · AI feedback needs provider configuration · No code execution</p></footer>
  </main>;
}
