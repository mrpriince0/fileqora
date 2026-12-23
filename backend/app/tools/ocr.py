import shutil
import subprocess
from pathlib import Path

from pypdf import PdfWriter

from ..core.errors import ToolError
from .common import Result
from .image import load
from .pdf import render_pages

LANGS = {"eng", "hin", "eng+hin"}


def _tesseract(image: Path, base: Path, lang: str, output: str) -> Path:
    binary = shutil.which("tesseract")
    if not binary:
        raise ToolError("Tesseract OCR is not installed on the server.")
    done = subprocess.run([binary, str(image), str(base), "-l", lang, output], capture_output=True)
    if done.returncode:
        raise ToolError("OCR failed. The language pack may be missing on the server.")
    return base.with_suffix(f".{output}")


def _lang(options: dict) -> str:
    lang = options.get("language", "eng")
    if lang not in LANGS:
        raise ToolError("Unsupported OCR language.")
    return lang


def ocr_image(inputs, out, options):
    lang = _lang(options)
    prepared = out / "_input.png"
    load(inputs[0]).convert("RGB").save(prepared)
    text = _tesseract(prepared, out / inputs[0].stem, lang, "txt")
    prepared.unlink()
    if not text.read_text(encoding="utf-8").strip():
        raise ToolError("No text was recognised in this image.")
    return Result(text, "OCR is not perfect. Please proofread the text.")


def ocr_pdf(inputs, out, options):
    lang = _lang(options)
    writer = PdfWriter()
    for number, image in render_pages(inputs[0], 200):
        if number > 50:
            raise ToolError("OCR is limited to 50 pages per file.")
        png = out / f"_p{number}.png"
        image.save(png, dpi=(200, 200))
        page = _tesseract(png, out / f"_p{number}", lang, "pdf")
        writer.append(str(page))
        png.unlink()
    target = out / f"{inputs[0].stem}-searchable.pdf"
    with target.open("wb") as handle:
        writer.write(handle)
    for leftover in out.glob("_p*.pdf"):
        leftover.unlink()
    return Result(target, "Pages are re-rendered as images with a searchable text layer. Please proofread.")
