import io
from pathlib import Path

import pikepdf
import pypdfium2 as pdfium
from PIL import Image
from pypdf import PdfReader, PdfWriter

from ..core.errors import ToolError
from .common import Result, bundle, int_option, open_pdf, parse_pages


def _save(writer: PdfWriter, target: Path) -> Result:
    with target.open("wb") as handle:
        writer.write(handle)
    return Result(target)


def _copy(reader: PdfReader, pages: list[int], target: Path) -> Result:
    writer = PdfWriter()
    for index in pages:
        writer.add_page(reader.pages[index])
    return _save(writer, target)


def merge(inputs, out, options):
    writer = PdfWriter()
    total = 0
    for path in inputs:
        reader = open_pdf(path)
        total += len(reader.pages)
        if total > 1000:
            raise ToolError("The merged PDF would exceed 1000 pages.")
        writer.append(reader)
    return _save(writer, out / "merged.pdf")


def split(inputs, out, options):
    reader = open_pdf(inputs[0])
    total = len(reader.pages)
    spec = str(options.get("ranges") or "").strip()
    groups = [parse_pages(g, total) for g in spec.split(";")] if spec else [[i] for i in range(total)]
    if len(groups) > 300:
        raise ToolError("Too many split ranges.")
    files = [_copy(reader, pages, out / f"{inputs[0].stem}-part{n}.pdf").path for n, pages in enumerate(groups, 1)]
    return bundle(files, out, f"{inputs[0].stem}-split")


def extract_pages(inputs, out, options):
    reader = open_pdf(inputs[0])
    pages = parse_pages(options.get("pages", ""), len(reader.pages))
    return _copy(reader, pages, out / f"{inputs[0].stem}-extracted.pdf")


def delete_pages(inputs, out, options):
    reader = open_pdf(inputs[0])
    drop = set(parse_pages(options.get("pages", ""), len(reader.pages)))
    keep = [i for i in range(len(reader.pages)) if i not in drop]
    if not keep:
        raise ToolError("You cannot delete every page.")
    return _copy(reader, keep, out / f"{inputs[0].stem}-edited.pdf")


def reorder_pages(inputs, out, options):
    reader = open_pdf(inputs[0])
    pages = parse_pages(options.get("order", ""), len(reader.pages))
    if sorted(pages) != list(range(len(reader.pages))):
        raise ToolError(f"List every page from 1 to {len(reader.pages)} exactly once.")
    return _copy(reader, pages, out / f"{inputs[0].stem}-reordered.pdf")


def rotate(inputs, out, options):
    reader = open_pdf(inputs[0])
    angle = int_option(options, "angle", 90, 90, 270)
    if angle % 90:
        raise ToolError("Angle must be 90, 180 or 270.")
    total = len(reader.pages)
    spec = str(options.get("pages") or "").strip()
    selected = set(parse_pages(spec, total)) if spec else set(range(total))
    writer = PdfWriter()
    writer.append(reader)
    for index in selected:
        writer.pages[index].rotate(angle)
    return _save(writer, out / f"{inputs[0].stem}-rotated.pdf")


# level -> (JPEG quality, longest image edge in pixels)
LEVELS = {"low": (85, 2800), "recommended": (70, 1900), "high": (45, 1200)}


def compress(inputs, out, options):
    source = inputs[0]
    open_pdf(source)
    level = options.get("level", "recommended")
    if level not in LEVELS:
        raise ToolError("Unknown compression level.")
    quality, edge = LEVELS[level]
    target = out / f"{source.stem}-compressed.pdf"
    with pikepdf.open(source) as pdf:
        seen = set()
        for page in pdf.pages:
            for raw in page.images.values():
                if raw.objgen in seen:
                    continue
                seen.add(raw.objgen)
                try:
                    _recompress(raw, quality, edge)
                except Exception:
                    continue  # unsupported image encodings stay untouched
        pdf.remove_unreferenced_resources()
        pdf.save(target, compress_streams=True, recompress_flate=True,
                 object_stream_mode=pikepdf.ObjectStreamMode.generate)
    if target.stat().st_size >= source.stat().st_size:
        target.write_bytes(source.read_bytes())
        return Result(target, "This PDF is already well optimised, so the original is returned unchanged.")
    return Result(target)


def _recompress(raw, quality: int, edge: int) -> None:
    # Skip masks and transparency: re-encoding them would damage the page.
    if "/SMask" in raw or "/Mask" in raw or raw.get("/ImageMask", False) or "/Decode" in raw:
        return
    if raw.get("/ColorSpace") not in (pikepdf.Name.DeviceRGB, pikepdf.Name.DeviceGray):
        return
    if raw.Width * raw.Height > 60_000_000:
        return
    image = pikepdf.PdfImage(raw).as_pil_image()
    if image.mode not in ("RGB", "L"):
        return
    image.thumbnail((edge, edge), Image.Resampling.LANCZOS)
    buffer = io.BytesIO()
    image.save(buffer, "JPEG", quality=quality, optimize=True)
    if buffer.tell() < len(raw.read_raw_bytes()):
        raw.write(buffer.getvalue(), filter=pikepdf.Name.DCTDecode)
        raw.Width, raw.Height = image.size
        raw.ColorSpace = pikepdf.Name.DeviceGray if image.mode == "L" else pikepdf.Name.DeviceRGB
        raw.BitsPerComponent = 8
        if "/DecodeParms" in raw:
            del raw["/DecodeParms"]


def render_pages(path: Path, dpi: int):
    """Yield (number, PIL image) with a cap on rendered pixels."""
    open_pdf(path)
    document = pdfium.PdfDocument(path)
    try:
        for number in range(len(document)):
            page = document[number]
            width, height = page.get_size()
            scale = min(dpi / 72, (25_000_000 / max(width * height, 1)) ** 0.5)
            yield number + 1, page.render(scale=scale).to_pil()
    finally:
        document.close()


def _to_images(fmt: str):
    def run(inputs, out, options):
        dpi = int_option(options, "dpi", 150, 72, 300)
        files = []
        for number, image in render_pages(inputs[0], dpi):
            target = out / f"{inputs[0].stem}-page{number}.{fmt}"
            if fmt == "jpg":
                image.convert("RGB").save(target, "JPEG", quality=90, dpi=(dpi, dpi))
            else:
                image.save(target, "PNG", dpi=(dpi, dpi))
            files.append(target)
        return bundle(files, out, f"{inputs[0].stem}-{fmt}")
    return run


pdf_to_jpg = _to_images("jpg")
pdf_to_png = _to_images("png")


def to_text(inputs, out, options):
    reader = open_pdf(inputs[0])
    text = "\n\n".join((page.extract_text() or "").strip() for page in reader.pages).strip()
    if not text:
        raise ToolError("No selectable text found. This looks like a scan: use OCR PDF.")
    target = out / f"{inputs[0].stem}.txt"
    target.write_text(text, encoding="utf-8")
    return Result(target)


def to_word(inputs, out, options):
    reader = open_pdf(inputs[0])
    if not any((p.extract_text() or "").strip() for p in reader.pages):
        raise ToolError("This PDF has no selectable text (a scan). Use OCR PDF instead.")
    from pdf2docx import Converter

    target = out / f"{inputs[0].stem}.docx"
    converter = Converter(str(inputs[0]))
    try:
        converter.convert(str(target))
    finally:
        converter.close()
    return Result(target, "Complex layouts, fonts and tables may differ from the original.")


def protect(inputs, out, options):
    password = str(options.get("password") or "")
    if not 6 <= len(password) <= 128:
        raise ToolError("Password must be 6-128 characters.")
    writer = PdfWriter()
    writer.append(open_pdf(inputs[0]))
    writer.encrypt(password, algorithm="AES-256")
    return _save(writer, out / f"{inputs[0].stem}-protected.pdf")


def unlock(inputs, out, options):
    password = str(options.get("password") or "")
    try:
        with pikepdf.open(inputs[0], password=password) as pdf:
            if not pdf.is_encrypted:
                raise ToolError("This PDF is not password protected.")
            if not password:
                raise ToolError("Enter the password for this PDF.")
            target = out / f"{inputs[0].stem}-unlocked.pdf"
            pdf.save(target)
    except pikepdf.PasswordError as exc:
        raise ToolError("Incorrect password.") from exc
    return Result(target)


def remove_metadata(inputs, out, options):
    open_pdf(inputs[0])
    target = out / f"{inputs[0].stem}-clean.pdf"
    with pikepdf.open(inputs[0]) as pdf:
        if "/Info" in pdf.trailer:
            del pdf.trailer["/Info"]
        if "/Metadata" in pdf.Root:
            del pdf.Root["/Metadata"]
        pdf.save(target)
    return Result(target, "Document properties removed. Metadata inside embedded images is not changed.")


def info(inputs, out, options):
    reader = open_pdf(inputs[0])
    box = reader.pages[0].mediabox
    lines = [f"Pages: {len(reader.pages)}",
             f"First page size: {float(box.width):.0f} x {float(box.height):.0f} pt",
             f"PDF version: {reader.pdf_header.replace('%PDF-', '')}"]
    lines += [f"{str(k).lstrip('/')}: {v}" for k, v in (reader.metadata or {}).items()]
    target = out / f"{inputs[0].stem}-info.txt"
    target.write_text("\n".join(lines), encoding="utf-8")
    return Result(target, " | ".join(lines[:3]))
