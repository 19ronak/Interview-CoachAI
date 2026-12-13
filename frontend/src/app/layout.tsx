import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Interview Coach AI | Interview Preparation Workspace",
  description: "Practice interview questions, improve your answers, and get structured AI feedback in a local guest workspace.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
