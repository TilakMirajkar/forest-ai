export interface Analysis {
  mood_score: number;
  mood_label: string;
  emotions: string[];
  topics: string[];
  summary: string;
  what_to_change: string[];
  what_to_keep: string[];
}

export interface Entry {
  id: number;
  content: string;
  mood: number | null;
  analysis: Analysis | null;
  analysis_status: "pending" | "done" | "failed";
  page_number: number | null;
  journal_id: number | null;
  created_at: string;
  updated_at: string;
}

export interface Journal {
  id: number;
  name: string;
  page_limit: number;
  pages_written: number;
  finished: boolean;
  created_at: string;
}

export interface WeeklyStats {
  entry_count: number;
  active_days: number;
  average_mood: number | null;
  previous_week_average_mood: number | null;
  change_vs_previous_week: number | null;
  best_day: { day: string; average_mood: number } | null;
  hardest_day: { day: string; average_mood: number } | null;
  top_topics: string[];
  top_emotions: string[];
  suggestions_to_change: string[];
  things_to_keep: string[];
}

export interface WeeklyReport {
  stats: WeeklyStats;
  narrative: string | null;
}

export interface TreeState {
  stage: string;
  stage_index: number;
  days_written: number;
  health: number;
  health_label: "thriving" | "healthy" | "wilting" | "dry" | "thirsty";
  weekly_average_mood: number | null;
}