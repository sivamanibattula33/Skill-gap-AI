"""
Skill extraction from resume and job description text using spaCy.
- Uses NER and noun chunks plus a simple skill lexicon to identify skills.
- Loads spaCy model once globally to avoid reload on every request.
"""
import re
from typing import Set

# Lazy load spacy; model loaded in get_nlp()
_nlp = None
_SKILL_PATTERN = re.compile(r"\b(skill|experience with|proficient in|knowledge of|expertise in)\s*[:\-]?\s*([^.;\n]+)", re.I)


def get_nlp():
    """Load spaCy model once globally. Call at app startup or first use."""
    global _nlp
    if _nlp is None:
        import spacy
        from app.config import get_settings
        model_name = get_settings().spacy_model_name
        try:
            _nlp = spacy.load(model_name)
        except OSError:
            # Fallback: download if not present
            spacy.cli.download(model_name)
            _nlp = spacy.load(model_name)
    return _nlp


def _extract_skills_hf_llm(text: str) -> set[str]:
    """Extract skills using Hugging Face text generation API."""
    import requests
    from app.config import get_settings
    settings = get_settings()

    # Note: Use router.huggingface.co/v1/chat/completions for newer HF inference routing.
    api_url = "https://router.huggingface.co/v1/chat/completions"
    headers = {"Authorization": f"Bearer {settings.huggingface_api_key}"}
    
    prompt = f"""You are an expert technical recruiter. Extract a comma-separated list of ONLY the technical and professional soft skills from the following text. 
Do NOT include locations (e.g., Hyderabad), company names, general actions (e.g., "won first prize"), or conversational text. Return ONLY the comma-separated list of skills, nothing else.

Text:
{text[:4000]}"""

    try:
        response = requests.post(
            api_url, 
            headers=headers, 
            json={"model": settings.hf_llm_model_name, "messages": [{"role": "user", "content": prompt}], "max_tokens": 250},
            timeout=8  # Important: Must be less than Next.js 30s proxy timeout
        )
        if response.status_code == 200:
            result = response.json()
            if 'choices' in result and len(result['choices']) > 0:
                raw_extracted = result['choices'][0]['message']['content']
                skills = set()
                for part in raw_extracted.split(','):
                    cleaned = _normalize_skill(part)
                    if cleaned and len(cleaned) > 1:
                        skills.add(cleaned)
                return skills
        else:
            print(f"HF LLM Extraction failed with status {response.status_code}. Response: {response.text}")
    except requests.exceptions.Timeout:
        print("HF LLM Extraction timed out after 8 seconds.")
    except Exception as e:
        print(f"HF LLM Extraction exception: {e}")
    
    return set()

def extract_skills(text: str) -> set[str]:
    """
    Extract skill-like phrases from free text.

    Strategy:
    1. Check if Hugging Face LLM API is configured. Use it if available.
    2. Fallback to spaCy explicit phrases and noun chunks if LLM fails or is unconfigured.
    """
    if not text or not text.strip():
        return set()
    text = text.strip()
    
    from app.config import get_settings
    settings = get_settings()
    
    if settings.huggingface_api_key:
        llm_skills = _extract_skills_hf_llm(text)
        if llm_skills:
            return llm_skills
            
    # --- FALLBACK LOGIC ---
    skills: Set[str] = set()

    # 1) Explicit skill phrases
    for m in _SKILL_PATTERN.finditer(text):
        phrase = m.group(2).strip()
        for part in re.split(r"[,;]", phrase):
            token = _normalize_skill(part)
            if token and len(token) > 1:
                skills.add(token)

    # 2) spaCy: noun chunks and relevant entities
    nlp = get_nlp()
    doc = nlp(text[:100000])  # cap length for perf
    for chunk in doc.noun_chunks:
        token = _normalize_skill(chunk.text)
        if token and 2 <= len(token) <= 50:
            skills.add(token)
    for ent in doc.ents:
        if ent.label_ in ("ORG", "PRODUCT", "GPE", "WORK_OF_ART"):
            token = _normalize_skill(ent.text)
            if token and 2 <= len(token) <= 50:
                skills.add(token)

    return skills


def _normalize_skill(s: str) -> str:
    """Lowercase, strip, collapse spaces. Empty or too short returns ''."""
    s = re.sub(r"\s+", " ", s).strip().lower()
    return s if len(s) > 1 else ""
