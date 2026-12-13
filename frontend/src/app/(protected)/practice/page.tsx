import { MessageSquare } from "lucide-react";
import PracticeStart from "@/components/practice-start";

export default function PracticePage() {
  return <section className="page-stack"><div className="page-heading"><div><p className="eyebrow"><MessageSquare size={13} /> PRACTICE INTERVIEW</p><h1>Set up a focused practice session.</h1><p className="muted">Choose a supported interview track, configure the session, review your choices, and then start.</p></div></div><PracticeStart /></section>;
}
