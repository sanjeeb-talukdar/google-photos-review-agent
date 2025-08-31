
import os
from fastapi import FastAPI, HTTPException, Query, Body
from fastapi.responses import RedirectResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from typing import Optional, List, Dict, Any
from datetime import datetime
from services.google_auth import get_auth_url, exchange_code_for_tokens, get_authorized_session
from services.photos import list_all_media_items_pagewise, extract_basic_item
from services.places import place_from_latlng
from agents.review_agent import draft_review
from models.schemas import ReviewDraftRequest, PostReviewRequest
from playworker.poster import post_review_to_maps

load_dotenv()
app = FastAPI(title="Google Photos → Reviews (by-date + playwright)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"ok": True, "service": "Google Photos → Reviews"}

@app.get("/auth/login")
def auth_login():
    url = get_auth_url()
    return RedirectResponse(url)

@app.get("/auth/callback")
def auth_callback(code: Optional[str] = None):
    if not code:
        raise HTTPException(400, "Missing OAuth code")
    tokens = exchange_code_for_tokens(code)
    return JSONResponse({"ok": True, "message":"OAuth successful", "token_store": os.getenv("TOKEN_STORE")})

@app.get("/review/by-date")
def review_by_date(date: str = Query(..., description="YYYY-MM-DD")):
    try:
        datetime.fromisoformat(date)
    except Exception:
        raise HTTPException(400, "Invalid date format. Use YYYY-MM-DD")

    service = get_authorized_session()
    items = list_all_media_items_pagewise(service, date_filter=date, limit=1000)

    if not items:
        return {"ok": True, "date": date, "places": [], "note": "No photos found for this date."}

    place_groups: Dict[str, Dict[str, Any]] = {}
    unknown_group_key = "_unknown_"

    for item in items:
        basic = extract_basic_item(item)
        lat, lng = basic.get("lat"), basic.get("lng")

        if lat is not None and lng is not None:
            place = place_from_latlng(lat, lng)
            name = place.get("name") if place else f"{lat:.5f},{lng:.5f}"
        else:
            name = None

        if not name:
            key = unknown_group_key
            group = place_groups.setdefault(key, {"place_name": None, "photos": [], "latlngs": set()})
        else:
            key = name
            group = place_groups.setdefault(key, {"place_name": name, "photos": [], "latlngs": set()})

        group["photos"].append(basic)
        if lat and lng:
            group["latlngs"].add((round(lat,5), round(lng,5)))

    results = []
    for key, grp in place_groups.items():
        place_name = grp.get("place_name")
        photos = grp.get("photos", [])
        photo_hints = [p.get("filename") for p in photos]
        visit_date = None
        for p in photos:
            if p.get("creationTime"):
                visit_date = p["creationTime"][:10]
                break
        needs_input = False
        highlights = ["Ambience", "Food"] if place_name else []
        negatives = []
        if not place_name:
            needs_input = True
            brief = "No location metadata - please confirm place name."
        else:
            brief = None
        draft = draft_review(
            place_name=place_name,
            visit_date=visit_date,
            rating=4,
            highlights=highlights,
            negatives=negatives,
            style="short",
            photo_hints=photo_hints
        )
        results.append({
            "place_name": place_name,
            "photo_count": len(photos),
            "photos": [{"filename": p.get("filename"), "baseUrl": p.get("baseUrl")} for p in photos],
            "visit_date": visit_date,
            "needs_input": needs_input,
            "note": brief,
            "draft_review": draft
        })
    return {"ok": True, "date": date, "places": results, "count": len(results)}

@app.post("/review/post")
def review_post(body: PostReviewRequest = Body(...)):
    try:
        res = post_review_to_maps(
            place_search_query=body.place_search_query or body.place_name,
            review_text=body.review_text,
            headless=body.headless,
            cookies_path=body.cookies_path
        )
        return {"ok": True, "posted": res}
    except Exception as e:
        raise HTTPException(500, str(e))
