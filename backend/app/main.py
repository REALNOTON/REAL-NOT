from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional
from typing_extensions import Annotated
from uuid import uuid4

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.services.clustering import make_fingerprint, room_code
from app.services.ocr.mock import MockOCRProvider
from app.services.privacy import mask_name
from app.services.prompt_generator import generate_prompt
from app.services.scoring import estimate

app = FastAPI(title="REAL/NOT API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)
ocr_provider = MockOCRProvider()

USERS: dict[str, dict] = {}
MATCHES: dict[str, dict] = {}
UPLOADS: dict[str, dict] = {}
EVIDENCE: dict[str, dict] = {}
VOTES: list[dict] = []


class UserCreate(BaseModel):
    display_name: Optional[str] = None
    platform: Optional[str] = None
    region: Optional[str] = None


class VoteCreate(BaseModel):
    voter_upload_id: Optional[str] = None
    vote: bool
    reason: Optional[str] = None


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def parse_dt(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="Invalid datetime format") from exc


def public_match(match: dict) -> Dict:
    evidence_items = [public_evidence(e) for e in EVIDENCE.values() if e["match_id"] == match["id"]]
    return {**match, "evidence": evidence_items, "upload_count": len(evidence_items)}


def public_evidence(item: dict) -> Dict:
    return {**item, "extracted_names": [mask_name(name) for name in item["extracted_names"]]}


def recalculate_match(match_id: str) -> Dict:
    match = MATCHES[match_id]
    evidence_items = [e for e in EVIDENCE.values() if e["match_id"] == match_id]
    votes_against = len([v for v in VOTES if v["match_id"] == match_id and not v["vote"]])
    score = estimate([e["extracted_names"] for e in evidence_items], match["lobby_capacity"], len(evidence_items), votes_against)
    match["estimated_confirmed_humans"] = score["confirmed_humans"]
    match["estimated_probable_humans"] = score["probable_humans"]
    match["estimated_unknown"] = score["unknown"]
    match["estimated_suspected_bots"] = score["suspected_bot_like"]
    match["confidence_score"] = score["confidence_score"]
    match["same_match_votes"] = len([v for v in VOTES if v["match_id"] == match_id and v["vote"]])
    match["different_match_votes"] = votes_against
    match["status"] = "likely_matched" if len(evidence_items) >= 2 else "collecting_evidence"
    match["updated_at"] = now_iso()
    return match


@app.get("/health")
def health() -> Dict:
    return {"status": "ok", "app": "REAL/NOT", "tagline": "Know your lobby."}


@app.post("/users")
def create_user(payload: UserCreate) -> Dict:
    user_id = str(uuid4())
    user = {"id": user_id, "created_at": now_iso(), "trust_score": 0.5, **payload.model_dump()}
    USERS[user_id] = user
    return user


@app.get("/matches")
def list_matches(status: Optional[str] = None, min_confidence: float = 0.0) -> List[Dict]:
    matches = [public_match(m) for m in MATCHES.values() if m["confidence_score"] >= min_confidence]
    if status:
        matches = [m for m in matches if m["status"] == status]
    return sorted(matches, key=lambda m: m["updated_at"], reverse=True)


@app.get("/matches/{match_id}")
def get_match(match_id: str) -> Dict:
    if match_id not in MATCHES:
        raise HTTPException(status_code=404, detail="Match not found")
    return public_match(MATCHES[match_id])


@app.post("/uploads/analyze")
async def upload_and_analyze(
    files: Annotated[List[UploadFile], File()],
    game: Annotated[str, Form()] = "Warzone",
    game_mode: Annotated[str, Form()] = "Battle Royale",
    map_name: Annotated[str, Form()] = "Unknown",
    platform: Annotated[str, Form()] = "Unknown",
    region: Annotated[str, Form()] = "Global",
    match_started_at: Annotated[Optional[str], Form()] = None,
    lobby_capacity: Annotated[int, Form()] = 100,
    user_claimed_names: Annotated[str, Form()] = "",
    user_id: Annotated[Optional[str], Form()] = None,
) -> Dict:
    if not files:
        raise HTTPException(status_code=400, detail="At least one file is required")
    match_time = parse_dt(match_started_at)
    claimed_names = [n.strip() for n in user_claimed_names.split(",") if n.strip()]
    first_ocr = None
    saved_upload_ids = []

    for upload in files:
        upload_id = str(uuid4())
        target = UPLOAD_DIR / f"{upload_id}-{upload.filename or 'upload.bin'}"
        data = await upload.read()
        target.write_bytes(data)
        ocr = ocr_provider.analyze_image(str(target))
        first_ocr = first_ocr or ocr
        UPLOADS[upload_id] = {
            "id": upload_id,
            "user_id": user_id,
            "image_path": str(target),
            "uploaded_at": now_iso(),
            "game": game,
            "game_mode": game_mode,
            "map_name": map_name,
            "platform": platform,
            "region": region,
            "match_started_at": match_started_at,
            "user_claimed_names": claimed_names,
        }
        saved_upload_ids.append(upload_id)

    names_for_match = claimed_names + (first_ocr.extracted_names if first_ocr else [])
    fingerprint = make_fingerprint(match_time, game, game_mode, map_name, names_for_match)
    existing = next((m for m in MATCHES.values() if m["fingerprint"] == fingerprint), None)
    if existing:
        match = existing
    else:
        match_id = str(uuid4())
        match = {
            "id": match_id,
            "fingerprint": fingerprint,
            "room_code": room_code(map_name, region, match_time, fingerprint),
            "created_at": now_iso(),
            "updated_at": now_iso(),
            "status": "collecting_evidence",
            "game": game,
            "game_mode": game_mode,
            "map_name": map_name,
            "platform": platform,
            "region": region,
            "match_started_at": match_started_at,
            "lobby_capacity": lobby_capacity,
            "estimated_confirmed_humans": 0,
            "estimated_probable_humans": 0,
            "estimated_unknown": lobby_capacity,
            "estimated_suspected_bots": 0,
            "confidence_score": 0.0,
            "same_match_votes": 0,
            "different_match_votes": 0,
        }
        MATCHES[match_id] = match

    for upload_id in saved_upload_ids:
        ocr = ocr_provider.analyze_image(UPLOADS[upload_id]["image_path"])
        UPLOADS[upload_id]["match_id"] = match["id"]
        evidence_id = str(uuid4())
        EVIDENCE[evidence_id] = {
            "id": evidence_id,
            "upload_id": upload_id,
            "match_id": match["id"],
            "evidence_type": "screenshot_analysis",
            "extracted_names": claimed_names + ocr.extracted_names,
            "placement": ocr.placement,
            "kills": ocr.kills,
            "is_victory": ocr.is_victory,
            "image_type": ocr.image_type,
            "confidence": ocr.confidence,
            "raw_ocr_text": ocr.raw_text,
            "warnings": ocr.warnings,
            "created_at": now_iso(),
        }
    recalculate_match(match["id"])
    return {"match": public_match(match), "room_code": match["room_code"], "upload_ids": saved_upload_ids}


@app.post("/matches/{match_id}/votes")
def vote_match(match_id: str, payload: VoteCreate) -> Dict:
    if match_id not in MATCHES:
        raise HTTPException(status_code=404, detail="Match not found")
    vote = {"id": str(uuid4()), "match_id": match_id, "created_at": now_iso(), **payload.model_dump()}
    VOTES.append(vote)
    recalculate_match(match_id)
    return {"vote": vote, "match": public_match(MATCHES[match_id])}


@app.post("/matches/{match_id}/recalculate")
def recalculate(match_id: str) -> Dict:
    if match_id not in MATCHES:
        raise HTTPException(status_code=404, detail="Match not found")
    return public_match(recalculate_match(match_id))


@app.get("/matches/{match_id}/export")
def export_match(match_id: str) -> Dict:
    return get_match(match_id)


@app.get("/matches/{match_id}/prompt")
def prompt(match_id: str, language: str = "en") -> Dict:
    if match_id not in MATCHES:
        raise HTTPException(status_code=404, detail="Match not found")
    return {"prompt": generate_prompt(MATCHES[match_id], language)}


@app.get("/methodology")
def methodology() -> Dict:
    return {
        "can_do": ["Group voluntary uploads into match rooms", "Estimate confirmed/probable/unknown/suspected bot-like slots", "Improve estimates through community votes"],
        "cannot_do": ["Access private servers", "Bypass game APIs", "Read game memory", "Provide official bot counts"],
        "mock_ocr": "Current OCR is MOCK_OCR_ONLY and must not be treated as real recognition.",
    }


@app.get("/match-rooms/board")
def board() -> List[Dict]:
    return list_matches()


@app.get("/match-rooms/{room_code}")
def get_room(room_code: str) -> Dict:
    match = next((m for m in MATCHES.values() if m["room_code"] == room_code), None)
    if not match:
        raise HTTPException(status_code=404, detail="Room not found")
    return public_match(match)


@app.get("/match-rooms/{room_code}/join-prompt")
def join_prompt(room_code: str) -> Dict:
    return {"message": f"Join REAL/NOT room {room_code} and add your match evidence to improve the estimate."}


@app.get("/pending")
def pending() -> List[Dict]:
    return [m for m in list_matches() if m["confidence_score"] < 0.5 or m["status"] == "collecting_evidence"]
