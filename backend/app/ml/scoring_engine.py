"""
Market-aware readiness score: weighted formula over skill match and coverage.
- Deterministic (no LLM); uses match rates and importance weighting.
- Normalized to 0–100 via sklearn MinMaxScaler-style linear scaling (configurable).
"""
from typing import List

import numpy as np

from app.models.schemas import SkillMatch


# Match status constants
MATCHED = "matched"
GAP = "gap"
BONUS = "bonus"

# Similarity threshold above which we consider "matched"
SIMILARITY_MATCH_THRESHOLD = 0.45

# Weight for "bonus" skills (resume has extra) vs strict match
BONUS_WEIGHT = 0.3
MATCH_WEIGHT = 1.0
GAP_WEIGHT = 0.0  # gaps reduce score via lower match rate


def build_skill_matches(
    resume_skills: List[str],
    job_skills: List[str],
    resume_embeddings: np.ndarray,
    job_embeddings: np.ndarray,
) -> List[SkillMatch]:
    """
    Build SkillMatch list: each resume skill -> matched/gap/bonus and similarity.
    Job-only skills (no resume match) become gaps; resume-only with no job match can be bonus.
    """
    from app.ml.similarity_engine import compute_similarity_matrix

    sim_matrix = compute_similarity_matrix(resume_embeddings, job_embeddings)
    job_matched: set[int] = set()  # job indices that have a resume match
    matches: List[SkillMatch] = []

    for i, r_skill in enumerate(resume_skills):
        if not job_skills:
            matches.append(SkillMatch(skill=r_skill, match_status=BONUS, similarity=None, source="resume"))
            continue
        j_best = int(np.argmax(sim_matrix[i]))
        sim = float(np.clip(sim_matrix[i, j_best], 0.0, 1.0))
        if sim >= SIMILARITY_MATCH_THRESHOLD:
            job_matched.add(j_best)
            matches.append(SkillMatch(skill=r_skill, match_status=MATCHED, similarity=round(sim, 4), source="both"))
        else:
            matches.append(SkillMatch(skill=r_skill, match_status=BONUS, similarity=round(sim, 4), source="resume"))

    for j, j_skill in enumerate(job_skills):
        if j not in job_matched:
            matches.append(SkillMatch(skill=j_skill, match_status=GAP, similarity=None, source="job"))

    return matches


def compute_readiness_score(
    skill_matches: List[SkillMatch],
    job_skills_count: int,
    resume_skills_count: int,
) -> float:
    """
    Weighted scoring formula (deterministic):

    - Match rate = (number of job skills matched) / max(1, job_skills_count)
    - Bonus factor = (resume-only skills that don't hurt) weighted by BONUS_WEIGHT
    - Raw = match_rate * 100 * MATCH_WEIGHT + bonus_component
    - Normalized to 0–100 via min/max scaling so we don't exceed 100.

    Formula:
      matched_count = count(match_status == "matched")
      match_rate = matched_count / max(1, job_skills_count)
      bonus_count = count(match_status == "bonus")
      bonus_component = min(bonus_count * BONUS_WEIGHT, 15)  # cap extra credit
      raw_score = match_rate * 85 + bonus_component  # 85 + 15 = 100
      return round(clip(raw_score, 0, 100), 1)
    """
    if job_skills_count == 0:
        return 50.0  # neutral if no job skills to match

    gap_count = sum(1 for m in skill_matches if m.match_status == GAP)
    matched_count = job_skills_count - gap_count  # job skills that have ≥1 resume match
    bonus_count = sum(1 for m in skill_matches if m.match_status == BONUS)

    match_rate = matched_count / job_skills_count
    bonus_component = min(bonus_count * BONUS_WEIGHT, 15.0)
    raw_score = match_rate * 85.0 + bonus_component
    return round(float(np.clip(raw_score, 0.0, 100.0)), 1)
