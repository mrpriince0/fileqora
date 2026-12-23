import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from pypdf import PdfReader

from ..core.config import get_settings
from ..core.errors import ToolError


@dataclass
class Result:
    path: Path
    note: str | None = None


@dataclass
class Tool:
    run: Callable[[list[Path], Path, dict], Result]
    accepts: tuple[str, ...]
    min_files: int = 1
    max_files: int = 1


def open_pdf(path: Path, password: str | None = None) -> PdfReader:
    try:
        reader = PdfReader(path)
        if reader.is_encrypted and not reader.decrypt(password or ""):
            raise ToolError("This PDF is password protected. Unlock it first with the correct password.")
        count = len(reader.pages)
    except ToolError:
        raise
    except Exception as exc:
        raise ToolError("The PDF is corrupted or unreadable.") from exc
    if count == 0:
        raise ToolError("The PDF has no pages.")
    if count > get_settings().max_pages:
        raise ToolError(f"PDFs are limited to {get_settings().max_pages} pages.")
    return reader


def parse_pages(spec: str, total: int) -> list[int]:
    """'1-3,5' -> [0,1,2,4]. Order is preserved; '5-3' counts down."""
    pages: list[int] = []
    for part in str(spec).replace(" ", "").split(","):
        start, dash, end = part.partition("-")
        if not start.isdigit() or (dash and not end.isdigit()):
            raise ToolError("Enter pages like 1-3,5,8.")
        a, b = int(start), int(end or start)
        if not (1 <= a <= total and 1 <= b <= total):
            raise ToolError(f"Page numbers must be between 1 and {total}.")
        step = 1 if b >= a else -1
        pages.extend(range(a - 1, b - 1 + step, step))
        if len(pages) > get_settings().max_pages:
            raise ToolError("Too many pages selected.")
    return pages


def int_option(options: dict, key: str, default: int, low: int, high: int) -> int:
    try:
        value = int(options.get(key) or default)
    except (TypeError, ValueError) as exc:
        raise ToolError(f"'{key}' must be a number.") from exc
    if not low <= value <= high:
        raise ToolError(f"'{key}' must be between {low} and {high}.")
    return value


def bundle(files: list[Path], out_dir: Path, name: str) -> Result:
    """One file is returned directly, several are zipped."""
    if len(files) == 1:
        return Result(files[0])
    target = out_dir / f"{name}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for index, file in enumerate(files):
            arcname = file.name
            if arcname in archive.namelist():
                arcname = f"{file.stem}-{index + 1}{file.suffix}"
            archive.write(file, arcname)
    for file in files:
        file.unlink()
    return Result(target)
