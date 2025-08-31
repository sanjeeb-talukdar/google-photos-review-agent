
from pydantic import BaseModel
from typing import List, Optional
class ReviewDraftRequest(BaseModel):
    place_name: Optional[str] = None
    visit_date: Optional[str] = None
    rating: int = 4
    highlights: Optional[List[str]] = None
    negatives: Optional[List[str]] = None
    style: Optional[str] = "short"
    photo_hints: Optional[List[str]] = None

class PostReviewRequest(BaseModel):
    place_name: Optional[str] = None
    place_search_query: Optional[str] = None
    review_text: str
    headless: bool = True
    cookies_path: Optional[str] = None
