import json
import re
import secrets
import time
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse

from ..core.errors import ToolError
from ..core.validation import check_mime, extension_of, validate_content
from ..tools.registry import HANDLERS

router = APIRouter(prefix="/api/v1")


@router.api_route("/health", methods=["GET", "HEAD"])
def health():
    return {"status": "ok"}


@router.get("/tools")
def tools(request: Request):
    settings = request.app.state.settings
    return {
        "tools": sorted(HANDLERS),
        "limits": {"max_file_mb": settings.max_file_mb, "max_total_mb": settings.max_total_mb,
                   "max_files": settings.max_files, "retention_minutes": settings.retention_minutes},
    }


def _safe_stem(filename: str) -> str:
    stem = re.sub(r"[^\w\- ]+", "_", Path(filename or "file").stem).strip()
    return stem[:60] or "file"


@router.post("/tools/{slug}", status_code=202)
async def run_tool(request: Request, slug: str, files: list[UploadFile] = File(default=[]), options: str = Form("{}")):
    state = request.app.state
    settings = state.settings
    client = request.client.host if request.client else "unknown"
    if settings.client_ip_header:  # otherwise every visitor shares the proxy's address
        client = request.headers.get(settings.client_ip_header) or client
    if not state.limiter.allow(client):
        raise HTTPException(429, "Too many requests. Please wait a minute.")
    handler = HANDLERS.get(slug)
    if not handler:
        raise HTTPException(404, "Unknown tool.")
    if slug == "pdf-to-word" and not settings.enable_pdf_to_word:
        raise HTTPException(503, "PDF to Word is disabled on this server.")
    try:
        parsed = json.loads(options) if len(options) < 4000 else None
    except (ValueError, RecursionError):
        parsed = None
    if not isinstance(parsed, dict):
        raise HTTPException(422, "Invalid options.")
    if not handler.min_files <= len(files) <= min(handler.max_files, settings.max_files):
        raise HTTPException(422, f"This tool accepts {handler.min_files}-{min(handler.max_files, settings.max_files)} file(s).")

    job = None
    try:
        job = state.jobs.create(slug)
        saved, total = [], 0
        for index, upload in enumerate(files):
            ext = extension_of(upload.filename)
            if ext not in handler.accepts:
                raise ToolError("Unsupported file type. Allowed: " + ", ".join(handler.accepts))
            check_mime(ext, upload.content_type)
            # Server-chosen folder per file: no collisions, no path traversal.
            folder = job.directory / "in" / str(index)
            folder.mkdir()
            path = folder / f"{_safe_stem(upload.filename)}.{ext}"
            size = 0
            with path.open("xb") as target:
                while chunk := await upload.read(1024 * 1024):
                    size += len(chunk)
                    total += len(chunk)
                    if size > settings.max_file_mb * 1024 * 1024 or total > settings.max_total_mb * 1024 * 1024:
                        raise ToolError(f"Limit is {settings.max_file_mb} MB per file, {settings.max_total_mb} MB in total.")
                    target.write(chunk)
            validate_content(path, ext, settings)
            saved.append(path)
    except ToolError as exc:
        if job:
            state.jobs.discard(job)
        raise HTTPException(422, str(exc))
    except BaseException:
        if job:
            state.jobs.discard(job)
        raise
    job.input_bytes = total
    state.jobs.submit(job, saved, parsed)
    return {"job_id": job.id, "token": job.token}


def _authorised_job(request: Request, job_id: str, token: str):
    job = request.app.state.jobs.jobs.get(job_id)
    expired = job and time.time() - job.created > request.app.state.settings.retention_minutes * 60
    if not job or expired or not secrets.compare_digest(job.token.encode(), token.encode()):
        raise HTTPException(404, "File not found or already deleted.")
    return job


@router.get("/jobs/{job_id}")
def job_status(request: Request, job_id: str, token: str):
    job = _authorised_job(request, job_id, token)
    done = job.status == "done"
    return {
        "status": job.status, "error": job.error, "note": job.note,
        "input_bytes": job.input_bytes,
        "output_bytes": job.output.stat().st_size if done else None,
        "filename": job.output.name if done else None,
    }


@router.get("/jobs/{job_id}/download")
def download(request: Request, job_id: str, token: str):
    job = _authorised_job(request, job_id, token)
    if job.status != "done" or not job.output or not job.output.is_file():
        raise HTTPException(404, "File not found or already deleted.")
    return FileResponse(job.output, filename=job.output.name, media_type="application/octet-stream",
                        headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"})


@router.delete("/jobs/{job_id}", status_code=204)
def delete_job(request: Request, job_id: str, token: str):
    job = _authorised_job(request, job_id, token)
    if job.status in ("queued", "processing"):
        raise HTTPException(409, "The job is still running.")
    request.app.state.jobs.discard(job)
