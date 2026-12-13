export type InterviewType = "HR" | "Technical" | "Python" | "Java" | "JavaScript" | "SQL" | "Web Development" | "Technical Web Development" | "Cybersecurity" | "Data Analytics" | "General Software Engineering" | "Fresher";
export type Difficulty = "Easy" | "Medium" | "Hard";
export interface Question { question_id: string | number; text: string; category: string; difficulty: string; tags: string[]; }
export interface Evaluation {
  score: number;
  accuracy: number;
  relevance: number;
  clarity: number;
  completeness: number;
  technical_understanding: number;
  communication: number;
  confidence: number;
  structure: number;
  what_was_good: string[] | string;
  what_could_improve: string[] | string;
  learning_tip: string;
  ideal_answer: string;
  dimension_feedback?: Record<string, string>;
  ai_used?: boolean;
  sample_answer_available?: boolean;
  follow_up_question?: string | null;
  follow_up_questions?: string[];
  [key: string]: unknown;
}
export interface InterviewReport {
  overall_score: number;
  questions_answered: number;
  strong_areas: string[] | string;
  areas_for_improvement: string[] | string;
  technical_performance: number;
  communication_performance: number;
  dimension_scores: Record<string, number>;
  recommended_preparation: string[] | string;
  follow_ups: number;
  [key: string]: unknown;
}
export interface Turn { question: Question; answer: string; evaluation?: Evaluation | null; }
export interface SessionDetail { id: string; interview_type: string; difficulty: string; status: string; max_questions: number; questions_answered: number; current_question?: Question | null; turns: Turn[]; report?: InterviewReport | null; }
export interface StartResponse { session_id: string; question: Question; }
export interface AnswerResponse { success: boolean; evaluation?: Evaluation; next_question?: Question | null; finished?: boolean; error?: string; report?: InterviewReport; }
export interface SessionResponse extends SessionDetail { report?: InterviewReport | null; }
