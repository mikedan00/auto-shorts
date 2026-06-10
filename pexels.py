# pexels.py
# PEXELS API로 검색하여 첫 결과를 다운로드
import os
import requests
from pathlib import Path
from typing import Optional

PEXELS_API_KEY = os.environ.get("PEXELS_API_KEY")  # 환경변수로 지정

SEARCH_PHOTO_URL = "https://api.pexels.com/v1/search"
SEARCH_VIDEO_URL = "https://api.pexels.com/videos/search"

HEADERS = {"Authorization": PEXELS_API_KEY} if PEXELS_API_KEY else {}

def download_url(url: str, out_path: str):
    resp = requests.get(url, stream=True, timeout=30)
    resp.raise_for_status()
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "wb") as f:
        for chunk in resp.iter_content(1024 * 32):
            if chunk:
                f.write(chunk)
    return out_path

def search_photo_and_download(query: str, out_dir: str = "assets/images", size_preference: str = "original") -> Optional[str]:
    if not PEXELS_API_KEY:
        return None
    params = {"query": query, "per_page": 1}
    r = requests.get(SEARCH_PHOTO_URL, headers=HEADERS, params=params, timeout=15)
    if r.status_code != 200:
        return None
    data = r.json()
    photos = data.get("photos") or []
    if not photos:
        return None
    photo = photos[0]
    # size_preference: original, large, medium, small
    src = photo.get("src", {}).get("original") or photo.get("src", {}).get("large")
    if not src:
        return None
    filename = Path(out_dir) / f"{query[:40].replace(' ', '_')}_{photo['id']}.jpg"
    return download_url(src, str(filename))

def search_video_and_download(query: str, out_dir: str = "assets/videos") -> Optional[str]:
    if not PEXELS_API_KEY:
        return None
    params = {"query": query, "per_page": 1}
    r = requests.get(SEARCH_VIDEO_URL, headers=HEADERS, params=params, timeout=15)
    if r.status_code != 200:
        return None
    data = r.json()
    videos = data.get("videos") or []
    if not videos:
        return None
    video = videos[0]
    # pick the first file
    files = video.get("video_files", [])
    if not files:
        return None
    src = files[0].get("link")
    filename = Path(out_dir) / f"{query[:40].replace(' ', '_')}_{video['id']}.mp4"
    return download_url(src, str(filename))
