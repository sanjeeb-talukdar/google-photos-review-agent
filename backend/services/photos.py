
from typing import List, Dict, Any, Optional
def list_all_media_items_pagewise(service, date_filter: Optional[str]=None, limit: int=1000) -> List[Dict[str, Any]]:
    collected = []
    nextPageToken = None
    while True:
        resp = service.mediaItems().list(pageSize=100, pageToken=nextPageToken).execute()
        media = resp.get("mediaItems", [])
        for m in media:
            if date_filter:
                ctime = m.get("mediaMetadata", {}) and m.get("mediaMetadata", {}).get("creationTime")
                if ctime and ctime.startswith(date_filter):
                    collected.append(m)
            else:
                collected.append(m)
            if len(collected) >= limit:
                return collected[:limit]
        nextPageToken = resp.get("nextPageToken")
        if not nextPageToken:
            break
    return collected[:limit]

def extract_basic_item(item: Dict[str, Any]) -> Dict[str, Any]:
    meta = item.get("mediaMetadata", {}) or {}
    photo_meta = meta.get("photo", {}) or {}
    location = item.get("location", {}) or {}
    lat = None
    lng = None
    if location:
        lat = location.get("latitude") or location.get("lat")
        lng = location.get("longitude") or location.get("lng")
    mloc = meta.get("location", {}) or {}
    if not lat and mloc:
        lat = mloc.get("latitude") or mloc.get("lat")
        lng = mloc.get("longitude") or mloc.get("lng")
    return {
        "id": item.get("id"),
        "filename": item.get("filename"),
        "mimeType": item.get("mimeType"),
        "baseUrl": item.get("baseUrl"),
        "creationTime": meta.get("creationTime") or item.get("creationTime"),
        "lat": lat,
        "lng": lng,
        "cameraMake": photo_meta.get("cameraMake"),
        "cameraModel": photo_meta.get("cameraModel"),
    }
