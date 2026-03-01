"""
Semantic similarity via cosine similarity on embeddings.
- Resume skills vs job skills: each resume skill gets best-match score.
- Uses sklearn cosine_similarity for batch computation.
"""
from typing import List, Tuple

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


def compute_similarity_matrix(
    resume_embeddings: np.ndarray,
    job_embeddings: np.ndarray,
) -> np.ndarray:
    """
    Pairwise cosine similarities: resume_embeddings (R x D) vs job_embeddings (J x D).
    Returns (R x J) matrix; entry [i,j] = cosine(resume_i, job_j).

    Cosine similarity: dot(a,b)/(||a||*||b||). With normalized embeddings (as we use)
    this is just dot(a,b). Range [-1, 1]; we treat as [0, 1] after thresholding.
    """
    if resume_embeddings.size == 0 or job_embeddings.size == 0:
        return np.zeros((len(resume_embeddings), len(job_embeddings)), dtype=np.float32)
    return cosine_similarity(resume_embeddings, job_embeddings).astype(np.float32)


def match_skills_to_job(
    resume_skills: List[str],
    job_skills: List[str],
    resume_embeddings: np.ndarray,
    job_embeddings: np.ndarray,
    threshold: float = 0.35,
) -> List[Tuple[str, str, float]]:
    """
    For each resume skill, find best-matching job skill and similarity.
    Returns list of (resume_skill, best_job_skill, similarity).
    """
    if not resume_skills or not job_skills:
        return []
    sim = compute_similarity_matrix(resume_embeddings, job_embeddings)
    results = []
    for i, r_skill in enumerate(resume_skills):
        j_best = int(np.argmax(sim[i]))
        score = float(np.clip(sim[i, j_best], 0.0, 1.0))
        if score >= threshold:
            results.append((r_skill, job_skills[j_best], score))
        else:
            results.append((r_skill, job_skills[j_best], score))  # still return for "bonus" vs "gap" logic
    return results
