
import os
from typing import List, Optional
import openai

OPENAI_KEY = os.getenv("OPENAI_API_KEY")
if OPENAI_KEY:
    openai.api_key = OPENAI_KEY

def _template_review(place_name: Optional[str], visit_date: Optional[str], rating: int,
                     highlights: List[str], negatives: List[str], style: str,
                     photo_hints: List[str]) -> str:
    stars = "★" * int(rating) + "☆" * (5 - int(rating))
    place = place_name or "this place"
    h = (", ".join(highlights)) if highlights else "good food and ambience"
    n = (", ".join(negatives)) if negatives else None
    date_txt = f" on {visit_date}" if visit_date else ""
    body_short = f"{stars}\\nVisited {place}{date_txt}. Loved {h}."
    if n:
        body_short += f" Could be better: {n}."
    body_short += " Worth a visit!"
    if style == "long":
        body_short += "\\n\\nFood: " + (", ".join(highlights) if highlights else "Tasty overall") + "."
        if n:
            body_short += f"\\nCons: {n}."
        body_short += "\\nService & Ambience were pleasant. Pricing felt fair for the quality."
    return body_short.strip()

def _openai_review(place_name: Optional[str], visit_date: Optional[str], rating: int,
                   highlights: List[str], negatives: List[str], style: str,
                   photo_hints: List[str]) -> Optional[str]:
    try:
        if not OPENAI_KEY:
            return None
        system = "You are a concise, friendly food reviewer. Keep it authentic and helpful."
        prompt = (
            f"Draft a {style} Google review with rating {rating}/5 for {place_name or 'the venue'}. "
            f"Visit date: {visit_date or 'unknown'}. Highlights: {highlights or []}. "
            f"Negatives: {negatives or []}. Photo hints: {photo_hints or []}. "
            "Avoid flowery language; be specific."
        )
        resp = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[{"role":"system","content":system},{"role":"user","content":prompt}],
            temperature=0.7,
            max_tokens=250 if style=="short" else 500
        )
        return resp.choices[0].message['content'].strip()
    except Exception:
        return None

def draft_review(place_name: Optional[str], visit_date: Optional[str], rating: int,
                 highlights: List[str], negatives: List[str], style: str,
                 photo_hints: List[str]) -> str:
    ai = _openai_review(place_name, visit_date, rating, highlights, negatives, style, photo_hints)
    if ai:
        return ai
    return _template_review(place_name, visit_date, rating, highlights, negatives, style, photo_hints)
