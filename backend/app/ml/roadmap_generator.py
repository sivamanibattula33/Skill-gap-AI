"""
30-day personalized improvement roadmap from gap analysis.
- Deterministic: prioritizes by gap importance, spreads actions over 4 weeks.
- No LLM; structured templates and skill-based suggestions.
"""
import json
from app.models.schemas import GapItem, RoadmapItem
from app.config import get_settings


def _generate_roadmap_hf_llm(gaps: list[GapItem], target_role: str) -> list[RoadmapItem] | None:
    """Use Hugging Face generative AI to build a customized 30-day learning plan."""
    import requests
    settings = get_settings()

    api_url = "https://router.huggingface.co/v1/chat/completions"
    headers = {"Authorization": f"Bearer {settings.huggingface_api_key}"}

    gap_skills = [g.skill for g in gaps[:5]] # use top 5 gaps
    gaps_str = ", ".join(gap_skills)

    prompt = f"""You are an expert technical career coach. Create a 30-day professional improvement roadmap for a candidate aiming to become a "{target_role}".
The candidate lacks the following critical skills: {gaps_str}.

You MUST return a pure JSON array containing exactly 4 objects (one for each phase). Do NOT use markdown code blocks or text outside the JSON.
Format:
[
  {{
    "day_range": "Day 1-7",
    "focus_area": "Short title (e.g., Foundations of X & Y)",
    "actions": ["Actionable step 1", "Actionable step 2"],
    "success_metric": "Clear measurable outcome"
  }},
  // ... continue for Day 8-14, Day 15-21, Day 22-30
]
"""
    try:
        response = requests.post(
            api_url,
            headers=headers,
            json={"model": settings.hf_llm_model_name, "messages": [{"role": "user", "content": prompt}], "max_tokens": 800},
            timeout=25 
        )
        if response.status_code == 200:
            result = response.json()
            if 'choices' in result and len(result['choices']) > 0:
                raw_extracted = result['choices'][0]['message']['content'].strip()
                # Strip potential markdown formatting that LLMs sometimes hallucinate
                if raw_extracted.startswith("```json"):
                    raw_extracted = raw_extracted.split("```json")[-1].split("```")[0].strip()
                elif raw_extracted.startswith("```"):
                     raw_extracted = raw_extracted.split("```")[-1].split("```")[0].strip()

                data = json.loads(raw_extracted)
                if isinstance(data, list) and len(data) > 0:
                    roadmap = []
                    for item in data:
                        roadmap.append(
                            RoadmapItem(
                                day_range=item.get("day_range", ""),
                                focus_area=item.get("focus_area", ""),
                                actions=item.get("actions", []),
                                success_metric=item.get("success_metric", "")
                            )
                        )
                    return roadmap
        else:
            print(f"HF Roadmap Extraction failed with status {response.status_code}. Response: {response.text}")
    except Exception as e:
        print(f"HF Roadmap Extraction exception: {e}")
        
    return None

def generate_roadmap(gaps: list[GapItem], target_role: str) -> list[RoadmapItem]:
    """
    Build a 30-day roadmap from gaps.
    Attempts to use Hugging Face AI. Fallbacks to deterministic template if unavailable.
    """
    settings = get_settings()

    if not gaps:
        return _default_roadmap(target_role)

    # Attempt AI Roadmap
    if settings.huggingface_api_key:
        roadmap = _generate_roadmap_hf_llm(gaps, target_role)
        if roadmap:
            return roadmap

    # Fallback Priority-Based Static Logic
    sorted_gaps = sorted(gaps, key=lambda g: g.importance, reverse=True)

    roadmap: list[RoadmapItem] = []
    phases = [
        ("Day 1-7", 2),
        ("Day 8-14", 2),
        ("Day 15-21", 2),
        ("Day 22-30", 2),
    ]
    idx = 0
    for day_range, max_items in phases:
        focus_skills = []
        actions = []
        for _ in range(max_items):
            if idx >= len(sorted_gaps):
                break
            g = sorted_gaps[idx]
            focus_skills.append(g.skill)
            actions.append(_action_for_gap(g))
            idx += 1
        if focus_skills:
            roadmap.append(
                RoadmapItem(
                    day_range=day_range,
                    focus_area=", ".join(focus_skills),
                    actions=actions,
                    success_metric="Complete at least one learning resource per skill",
                )
            )

    if not roadmap:
        return _default_roadmap(target_role)
    return roadmap


def _action_for_gap(gap: GapItem) -> str:
    """Single actionable suggestion for a gap."""
    if gap.suggestion:
        return gap.suggestion
    return f"Learn or practice: {gap.skill} (e.g. course, project, or documentation)"


def _default_roadmap(target_role: str) -> list[RoadmapItem]:
    """When there are no gaps, suggest general improvement."""
    return [
        RoadmapItem(
            day_range="Day 1-7",
            focus_area="Role alignment",
            actions=[f"Review 3 job descriptions for {target_role} and note common requirements"],
            success_metric="List of top 5 required skills",
        ),
        RoadmapItem(
            day_range="Day 8-14",
            focus_area="Portfolio & resume",
            actions=["Update resume with metrics and outcomes", "Add or refine 1 project relevant to the role"],
            success_metric="Resume updated",
        ),
        RoadmapItem(
            day_range="Day 15-21",
            focus_area="Practice",
            actions=["Do 1 mock interview or practice task in the role's domain"],
            success_metric="One practice session done",
        ),
        RoadmapItem(
            day_range="Day 22-30",
            focus_area="Apply",
            actions=["Apply to 3 roles and request feedback if possible"],
            success_metric="3 applications submitted",
        ),
    ]
