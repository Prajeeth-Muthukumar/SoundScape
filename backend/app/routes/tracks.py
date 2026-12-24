from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
from uuid import uuid4
from app.services.audio import get_audio_info

router = APIRouter(
    prefix="/tracks",
    tags=["Tracks"]
)

UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {".mp3", ".wav"}
MAX_FILE_SIZE = 20 * 1024 * 1024


@router.post("/", status_code=201)
def upload_track(file: UploadFile = File(...)):
    original_name = file.filename or ""
    extension = Path(original_name).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only MP3 and WAV files are allowed"
        )

    content = file.file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds 20 MiB"
        )

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    track_id = str(uuid4())
    filename = f"{track_id}{extension}"
    file_path = UPLOAD_DIR / filename

    file_path.write_bytes(content)

    try:
        audio_info = get_audio_info(file_path)

    except Exception as exc:
        file_path.unlink(missing_ok=True)

        detail = (
            str(exc)
            if isinstance(exc, ValueError)
            else "Unable to decode audio file"
        )

        raise HTTPException(
            status_code=400,
            detail=detail
        ) from exc

    return {
        "message": "Audio uploaded successfully",
        "track_id": track_id,
        "original_filename": original_name,
        "stored_filename": filename,
        "size_bytes": len(content),
        "audio_info": audio_info
    }