"""Content-based file checks. Extensions and client MIME types are never trusted alone."""
import re
import zipfile
from pathlib import Path

from .config import Settings
from .errors import ToolError

OLE = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
OOXML_MAIN = {"docx": "word/document.xml", "xlsx": "xl/workbook.xml", "pptx": "ppt/presentation.xml"}
ALIASES = {"jpeg": "jpg", "tif": "tiff", "heif": "heic"}
HEIF_BRANDS = (b"heic", b"heix", b"hevc", b"hevx", b"heim", b"heis", b"mif1", b"msf1")
MIME_PREFIXES = {
    "pdf": ("application/pdf",),
    "jpg": ("image/jpeg",), "png": ("image/png",), "webp": ("image/webp",),
    "bmp": ("image/bmp", "image/x-ms-bmp"), "tiff": ("image/tiff",),
}


def extension_of(filename: str) -> str:
    ext = Path(filename or "").suffix.lower().lstrip(".")
    return ALIASES.get(ext, ext)


def check_mime(ext: str, mime: str | None) -> None:
    allowed = MIME_PREFIXES.get(ext)
    if allowed and mime and mime != "application/octet-stream" and not mime.startswith(allowed):
        raise ToolError("The file type reported by your browser does not match its extension.")


def validate_content(path: Path, ext: str, settings: Settings) -> None:
    with path.open("rb") as handle:
        head = handle.read(1024)
    if not head:
        raise ToolError("The file is empty.")
    checks = {
        "pdf": lambda: b"%PDF-" in head,
        "jpg": lambda: head.startswith(b"\xff\xd8\xff"),
        "png": lambda: head.startswith(b"\x89PNG\r\n\x1a\n"),
        "webp": lambda: head[:4] == b"RIFF" and head[8:12] == b"WEBP",
        "bmp": lambda: head.startswith(b"BM"),
        "tiff": lambda: head[:4] in (b"II*\x00", b"MM\x00*"),
        "heic": lambda: head[4:8] == b"ftyp" and head[8:12] in HEIF_BRANDS,
        "rtf": lambda: head.startswith(b"{\\rtf"),
        "txt": lambda: b"\x00" not in head,
        "csv": lambda: b"\x00" not in head,
    }
    if ext in checks:
        if not checks[ext]():
            raise ToolError(f"This does not look like a valid .{ext} file.")
        if ext == "rtf":
            _check_rtf(path)
    elif ext in OOXML_MAIN:
        _check_ooxml(path, ext)
    elif ext in ("doc", "xls", "ppt"):
        if not settings.enable_legacy_office:
            raise ToolError(f"Legacy .{ext} files are disabled on this server. Save as .{ext}x and retry.")
        if not head.startswith(OLE):
            raise ToolError(f"This does not look like a valid .{ext} file.")
    else:
        raise ToolError("Unsupported file type.")


def _check_rtf(path: Path) -> None:
    data = path.read_bytes().upper()
    if any(word in data for word in (b"INCLUDEPICTURE", b"INCLUDETEXT", b"\\OBJDATA", b"DDEAUTO")):
        raise ToolError("RTF files with linked or embedded objects are not accepted.")


def _check_ooxml(path: Path, ext: str) -> None:
    """Reject zip bombs, macros and externally linked resources (SSRF / local file reads)."""
    try:
        with zipfile.ZipFile(path) as archive:
            infos = archive.infolist()
            names = {info.filename for info in infos}
            if OOXML_MAIN[ext] not in names:
                raise ToolError(f"This does not look like a valid .{ext} file.")
            if len(infos) > 5000 or sum(i.file_size for i in infos) > 500 * 1024 * 1024:
                raise ToolError("This document expands to an unsafe size.")
            if any(name.lower().endswith("vbaproject.bin") for name in names):
                raise ToolError("Documents containing macros are not accepted.")
            for name in names:
                if not name.endswith(".rels"):
                    continue
                xml = archive.read(name).decode("utf-8", "ignore")
                for rel in re.findall(r"<(?:\w+:)?Relationship\b[^>]*>", xml):
                    if re.search(r"TargetMode\s*=\s*[\"']External", rel) and "/hyperlink" not in rel:
                        raise ToolError("Documents with externally linked content are not accepted.")
    except zipfile.BadZipFile as exc:
        raise ToolError("The document is corrupted or password protected.") from exc
