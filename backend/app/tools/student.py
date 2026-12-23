"""Tools for online application forms: exact pixel size and file size in KB."""
import io

import img2pdf
from PIL import Image, ImageOps

from ..core.errors import ToolError
from .common import Result, int_option, open_pdf
from .image import load
from .pdf import render_pages

KB = 1024


def _jpeg(image: Image.Image, quality: int, **extra) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, "JPEG", quality=quality, **extra)
    return buffer.getvalue()


def _best_jpeg(image: Image.Image, max_bytes: int, dpi: int) -> tuple[bytes, int]:
    """Highest quality that still fits in max_bytes."""
    low, high, best = 10, 95, None
    while low <= high:
        quality = (low + high) // 2
        data = _jpeg(image, quality, dpi=(dpi, dpi), optimize=True)
        if len(data) <= max_bytes:
            best, low = (data, quality), quality + 1
        else:
            high = quality - 1
    if not best:
        raise ToolError("Cannot fit this size in that many KB. Increase the KB limit or reduce width and height.")
    return best


def _pad(data: bytes, minimum: int) -> bytes:
    """Grow a JPEG with standard comment blocks, which viewers ignore."""
    parts = [data[:2]]
    missing = minimum - len(data)
    while missing > 0:
        chunk = max(1, min(missing - 4, 65000))
        parts.append(b"\xff\xfe" + (chunk + 2).to_bytes(2, "big") + b" " * chunk)
        missing -= chunk + 4
    return b"".join(parts) + data[2:]


PER_INCH = {"cm": 2.54, "mm": 25.4, "inch": 1.0}


def _pixels(options: dict, key: str, default: int, unit: str, dpi: int) -> int:
    """Width or height in px, cm, mm or inch -> pixels at the chosen DPI."""
    try:
        value = float(options.get(key) or default)
        pixels = round(value if unit == "px" else value / PER_INCH[unit] * dpi)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ToolError(f"'{key}' must be a number.") from exc
    except KeyError as exc:
        raise ToolError("Unknown unit.") from exc
    if not 20 <= pixels <= 4000:
        raise ToolError(f"'{key}' works out to {pixels} px. It must be between 20 and 4000 px.")
    return pixels


def photo_resizer(inputs, out, options):
    dpi = int_option(options, "dpi", 200, 50, 600)
    unit = str(options.get("unit") or "px")
    width = _pixels(options, "width", 200, unit, dpi)
    height = _pixels(options, "height", 230, unit, dpi)
    max_kb = int_option(options, "max_kb", 50, 5, 5000)
    min_kb = int_option(options, "min_kb", 0, 0, 5000)
    if min_kb >= max_kb:
        raise ToolError("Minimum KB must be smaller than maximum KB.")
    image = load(inputs[0])
    if options.get("w"):  # area chosen in the browser, as percentages
        try:
            x, y, w, h = (float(options[k]) for k in ("x", "y", "w", "h"))
            box = (round(image.width * x / 100), round(image.height * y / 100),
                   round(image.width * (x + w) / 100), round(image.height * (y + h) / 100))
            if not (0 <= box[0] < box[2] <= image.width and 0 <= box[1] < box[3] <= image.height):
                raise ValueError
        except (KeyError, ValueError) as exc:
            raise ToolError("The selected area is not valid.") from exc
        image = image.crop(box)
    rgba = image.convert("RGBA")
    flat = Image.new("RGB", rgba.size, "white")
    flat.paste(rgba, mask=rgba.getchannel("A"))
    if options.get("fit") == "pad":
        result = ImageOps.pad(flat, (width, height), Image.Resampling.LANCZOS, color="white")
    else:
        result = ImageOps.fit(flat, (width, height), Image.Resampling.LANCZOS)
    data, _ = _best_jpeg(result, max_kb * KB, dpi)
    note = f"Image size: {width} x {height} px at {dpi} DPI."
    if len(data) < min_kb * KB:
        data = _pad(data, min_kb * KB)
        note += " The file was padded to reach the minimum size; the picture is unchanged."
    target = out / f"{inputs[0].stem}-{width}x{height}.jpg"
    target.write_bytes(data)
    return Result(target, note)


A4_PT = (img2pdf.mm_to_pt(210), img2pdf.mm_to_pt(297))
# (pixels per inch, JPEG quality), best first
STEPS = [(150, 85), (150, 70), (120, 65), (100, 60), (100, 45), (80, 40), (65, 35)]


def documents_to_pdf(inputs, out, options):
    max_kb = int_option(options, "max_kb", 500, 50, 20000)
    pages: list[Image.Image] = []
    for path in inputs:
        if path.suffix == ".pdf":
            count = len(open_pdf(path).pages)
            if len(pages) + count > 20:
                raise ToolError("This tool is limited to 20 pages in total.")
            pages += [image.convert("RGB") for _, image in render_pages(path, 150)]
        else:
            image = load(path).convert("RGBA")
            flat = Image.new("RGB", image.size, "white")
            flat.paste(image, mask=image.getchannel("A"))
            flat.thumbnail((1754, 1754), Image.Resampling.LANCZOS)
            pages.append(flat)
        if len(pages) > 20:
            raise ToolError("This tool is limited to 20 pages in total.")
    layout = img2pdf.get_layout_fun(A4_PT, border=(18, 18))
    for dpi, quality in STEPS:
        limit = round(11.69 * dpi)  # longest side of A4
        encoded = []
        for page in pages:
            copy = page.copy()
            copy.thumbnail((limit, limit), Image.Resampling.LANCZOS)
            encoded.append(_jpeg(copy, quality, optimize=True))
        data = img2pdf.convert(encoded, layout_fun=layout)
        if len(data) <= max_kb * KB:
            target = out / "documents.pdf"
            target.write_bytes(data)
            return Result(target, "Pages are saved as images, so text cannot be selected. Check that it is readable.")
    raise ToolError("Cannot fit these pages in that size. Raise the KB limit or use fewer pages.")
