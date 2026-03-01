export interface SkillMatch {
  skill: string;
  match_status: 'matched' | 'gap' | 'bonus';
  similarity: number | null;
  source: string;
}

export interface GapItem {
  skill: string;
  importance: number;
  suggestion: string | null;
}

export interface RoadmapItem {
  day_range: string;
  focus_area: string;
  actions: string[];
  success_metric: string | null;
}

export interface AnalysisResponse {
  readiness_score: number;
  target_role: string;
  skill_matches: SkillMatch[];
  gaps: GapItem[];
  roadmap: RoadmapItem[];
  resume_skills_count: number;
  job_skills_count: number;
  metadata: Record<string, unknown>;
}
