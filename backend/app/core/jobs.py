"""In-memory job queue. Each job runs in its own process so it can be killed on timeout."""
import asyncio
import multiprocessing as mp
import os
import secrets
import shutil
import signal
import time
from dataclasses import dataclass, field
from pathlib import Path

from .config import Settings
from .errors import ToolError


@dataclass
class Job:
    id: str
    token: str
    tool: str
    directory: Path
    status: str = "queued"
    error: str | None = None
    output: Path | None = None
    input_bytes: int = 0
    note: str | None = None
    created: float = field(default_factory=time.time)


def _child(conn, tool: str, inputs: list[str], out_dir: str, options: dict) -> None:
    if hasattr(os, "setsid"):
        os.setsid()  # own process group, so LibreOffice/Tesseract die with us
    from ..tools.registry import HANDLERS

    try:
        result = HANDLERS[tool].run([Path(p) for p in inputs], Path(out_dir), options)
        conn.send(("ok", str(result.path), result.note))
    except ToolError as exc:
        conn.send(("error", str(exc), None))
    except Exception:  # never leak file contents or paths
        conn.send(("error", "Processing failed. The file may be corrupted or unsupported.", None))


def _execute(job: Job, inputs: list[str], options: dict, timeout: int) -> tuple:
    context = mp.get_context("spawn")
    parent, child = context.Pipe(duplex=False)
    process = context.Process(target=_child, args=(child, job.tool, inputs, str(job.directory / "out"), options))
    process.start()
    child.close()
    try:
        if not parent.poll(timeout):
            return ("error", "Processing took too long and was stopped.", None)
        return parent.recv()
    except EOFError:
        return ("error", "Processing crashed. The file may be too complex.", None)
    finally:
        if hasattr(os, "killpg"):
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
        process.kill()
        process.join()
        parent.close()


class JobManager:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.jobs: dict[str, Job] = {}
        self._slots = asyncio.Semaphore(settings.max_concurrent_jobs)
        self._tasks: set[asyncio.Task] = set()
        settings.storage_dir.mkdir(parents=True, exist_ok=True, mode=0o700)

    def create(self, tool: str) -> Job:
        if sum(j.status in ("queued", "processing") for j in self.jobs.values()) >= self.settings.max_pending_jobs:
            raise ToolError("The server is busy. Please try again in a minute.")
        finished = sorted((j for j in self.jobs.values() if j.status in ("done", "failed")), key=lambda j: j.created)
        for old in finished[: max(0, len(self.jobs) + 1 - self.settings.max_stored_jobs)]:
            self.discard(old)  # protects the disk from being filled
        job_id = secrets.token_hex(16)
        directory = self.settings.storage_dir / job_id
        (directory / "in").mkdir(parents=True, mode=0o700)
        (directory / "out").mkdir(mode=0o700)
        job = Job(id=job_id, token=secrets.token_urlsafe(32), tool=tool, directory=directory)
        self.jobs[job_id] = job
        return job

    def submit(self, job: Job, inputs: list[Path], options: dict) -> None:
        task = asyncio.create_task(self._run(job, [str(p) for p in inputs], options))
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)

    async def _run(self, job: Job, inputs: list[str], options: dict) -> None:
        async with self._slots:
            job.status = "processing"
            try:
                kind, value, note = await asyncio.to_thread(
                    _execute, job, inputs, options, self.settings.job_timeout_seconds)
            except Exception:
                kind, value, note = "error", "Processing could not start.", None
        shutil.rmtree(job.directory / "in", ignore_errors=True)  # inputs are no longer needed
        if kind == "ok":
            job.output, job.note, job.status = Path(value), note, "done"
        else:
            job.error, job.status = value, "failed"

    def discard(self, job: Job) -> None:
        self.jobs.pop(job.id, None)
        shutil.rmtree(job.directory, ignore_errors=True)

    def cleanup(self) -> None:
        cutoff = time.time() - self.settings.retention_minutes * 60
        for job in list(self.jobs.values()):
            if job.created < cutoff and job.status in ("done", "failed"):
                self.discard(job)
        for path in self.settings.storage_dir.iterdir():  # leftovers from restarts
            if path.is_dir() and path.name not in self.jobs and path.stat().st_mtime < cutoff:
                shutil.rmtree(path, ignore_errors=True)
