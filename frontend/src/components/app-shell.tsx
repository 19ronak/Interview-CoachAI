"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Activity, BarChart3, BookOpen, ChevronRight, Code2,
  History, LayoutDashboard, Menu, MessageSquare, Moon, Settings, Sun, X,
} from "lucide-react";

type NavItem = { href: string; label: string; icon: typeof LayoutDashboard };
const navigation: NavItem[] = [
  { href: "/dashboard", label: "Overview", icon: LayoutDashboard },
  { href: "/practice", label: "Practice interview", icon: MessageSquare },
  { href: "/question-bank", label: "Question bank", icon: BookOpen },
  { href: "/coding", label: "Coding practice", icon: Code2 },
  { href: "/learning", label: "Learning roadmap", icon: Activity },
  { href: "/history", label: "Interview history", icon: History },
  { href: "/analytics", label: "Analytics", icon: BarChart3 },
  { href: "/settings", label: "Settings", icon: Settings },
];

export default function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const [dark, setDark] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);

  useEffect(() => {
    const saved = window.localStorage.getItem("interview-coach-theme");
    const selected = saved === "dark" ? "dark" : "light";
    document.documentElement.dataset.theme = selected;
    setDark(selected === "dark");
  }, []);

  useEffect(() => { setMenuOpen(false); }, [pathname]);

  useEffect(() => {
    const onThemeChange = (event: Event) => {
      const theme = (event as CustomEvent<string>).detail;
      if (theme !== "dark" && theme !== "light") return;
      document.documentElement.dataset.theme = theme;
      window.localStorage.setItem("interview-coach-theme", theme);
      setDark(theme === "dark");
    };
    window.addEventListener("interview-coach-theme-change", onThemeChange);
    return () => window.removeEventListener("interview-coach-theme-change", onThemeChange);
  }, []);

  function toggleTheme() {
    const next = dark ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    window.localStorage.setItem("interview-coach-theme", next);
    setDark(next === "dark");
  }

  return <div className="workspace-frame">
    <button className={`workspace-overlay ${menuOpen ? "is-visible" : ""}`} aria-label="Close navigation" tabIndex={menuOpen ? 0 : -1} onClick={() => setMenuOpen(false)} />
    <aside id="workspace-sidebar" className={`workspace-sidebar ${menuOpen ? "is-open" : ""}`} aria-label="Application navigation">
      <div className="workspace-brand-row"><Link className="workspace-brand" href="/dashboard"><span className="workspace-brand-mark">IC</span><span>Interview Coach<small>Preparation workspace</small></span></Link><button className="sidebar-close" type="button" aria-label="Close navigation" onClick={() => setMenuOpen(false)}><X size={18} /></button></div>
      <div className="sidebar-section-label">WORKSPACE</div>
      <nav className="workspace-nav" aria-label="Workspace navigation">
        {navigation.map(item => {
          const Icon = item.icon;
          const active = pathname === item.href || (item.href !== "/dashboard" && pathname.startsWith(`${item.href}/`));
          return <Link href={item.href} key={item.href} className={active ? "workspace-nav-link is-active" : "workspace-nav-link"} aria-current={active ? "page" : undefined} onClick={() => setMenuOpen(false)}><Icon size={17} strokeWidth={1.8} /><span>{item.label}</span>{active && <ChevronRight className="workspace-nav-current" size={14} />}</Link>;
        })}
      </nav>
      <div className="sidebar-bottom"><div className="guest-note"><span className="guest-note-mark" aria-hidden="true">G</span><span><strong>Local guest workspace</strong><small>No account or sign-in required</small></span></div><button className="theme-toggle workspace-theme-toggle" type="button" onClick={toggleTheme} aria-label={`Switch to ${dark ? "light" : "dark"} mode`}><span className="theme-toggle-icon">{dark ? <Sun size={16} /> : <Moon size={16} />}</span><span>{dark ? "Light appearance" : "Dark appearance"}</span><span className="theme-toggle-state">{dark ? "On" : "Off"}</span></button></div>
    </aside>
    <div className="workspace-main">
      <header className="workspace-topbar"><div className="workspace-topbar-left"><button className="mobile-nav-toggle" type="button" aria-label={menuOpen ? "Close navigation" : "Open navigation"} aria-expanded={menuOpen} aria-controls="workspace-sidebar" onClick={() => setMenuOpen(open => !open)}>{menuOpen ? <X size={20} /> : <Menu size={20} />}</button><span className="workspace-breadcrumb">Interview preparation <span>/</span> Workspace</span></div><div className="workspace-topbar-right"><span className="workspace-mode-label"><span className="mode-indicator" /> Guest mode</span><Link className="topbar-practice-link" href="/practice"><MessageSquare size={15} /> New practice</Link></div></header>
      <main className="workspace-content">{children}</main>
      <footer className="workspace-footer"><span>Interview Coach AI</span><span>Practice and feedback are coaching aids, not hiring decisions.</span><Link href="/#privacy">Data and privacy notes</Link></footer>
    </div>
  </div>;
}
