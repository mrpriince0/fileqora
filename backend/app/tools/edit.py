"""Text overlays (watermark, page numbers) and the visual page organizer."""
import io
import math
import re

from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

from ..core.config import get_settings
from ..core.errors import ToolError
from .common import Result, int_option, open_pdf, parse_pages

FONT = "Helvetica-Bold"
COLORS = {"grey": "#6b7280", "red": "#dc2626", "blue": "#2563eb", "black": "#000000"}


def _stamp(inputs, out, options, suffix: str, draw) -> Result:
    """Draw on selected pages. `draw(canvas, width, height, page_index, total)` uses visible coordinates."""
    reader = open_pdf(inputs[0])
    writer = PdfWriter()
    writer.append(reader)
    total = len(writer.pages)
    spec = str(options.get("pages") or "").strip()
    selected = set(parse_pages(spec, total)) if spec else set(range(total))
    for index, page in enumerate(writer.pages):
        if index not in selected:
            continue
        if page.rotation % 360:
            page.transfer_rotation_to_content()  # so "bottom" means what the reader sees
        box = page.cropbox
        width, height = float(box.width), float(box.height)
        buffer = io.BytesIO()
        layer = canvas.Canvas(buffer, pagesize=(float(box.right), float(box.top)))
        layer.translate(float(box.left), float(box.bottom))
        draw(layer, width, height, index, total)
        layer.save()
        page.merge_page(PdfReader(io.BytesIO(buffer.getvalue())).pages[0])
    target = out / f"{inputs[0].stem}-{suffix}.pdf"
    with target.open("wb") as handle:
        writer.write(handle)
    return Result(target)


def watermark(inputs, out, options):
    text = str(options.get("text") or "").strip()
    if not 1 <= len(text) <= 60:
        raise ToolError("Watermark text must be 1-60 characters.")
    try:
        text.encode("cp1252")
    except UnicodeEncodeError as exc:
        raise ToolError("Watermarks currently support English and Western European characters only.") from exc
    opacity = int_option(options, "opacity", 25, 5, 100) / 100
    color = COLORS.get(options.get("color") or "grey")
    layout = options.get("layout") or "diagonal"
    if not color or layout not in ("diagonal", "horizontal"):
        raise ToolError("Unknown watermark setting.")

    def draw(layer, width, height, index, total):
        angle = math.degrees(math.atan2(height, width)) if layout == "diagonal" else 0
        span = math.hypot(width, height) if layout == "diagonal" else width
        size = min(120, span * 0.7 / max(stringWidth(text, FONT, 1), 0.1))
        layer.translate(width / 2, height / 2)
        layer.rotate(angle)
        layer.setFillColor(HexColor(color))
        layer.setFillAlpha(opacity)
        layer.setFont(FONT, size)
        layer.drawCentredString(0, -size / 3, text)

    return _stamp(inputs, out, options, "watermarked", draw)


def page_numbers(inputs, out, options):
    position = options.get("position") or "bottom-center"
    if not re.fullmatch(r"(top|bottom)-(left|center|right)", position):
        raise ToolError("Unknown position.")
    style = options.get("style") or "n"
    if style not in ("n", "page-n", "n-of-total"):
        raise ToolError("Unknown number style.")
    start = int_option(options, "start", 1, 1, 100000)
    size = int_option(options, "size", 11, 6, 36)
    vertical, horizontal = position.split("-")

    def draw(layer, width, height, index, total):
        number = start + index
        label = {"n": f"{number}", "page-n": f"Page {number}",
                 "n-of-total": f"{number} / {start + total - 1}"}[style]
        y = 24 if vertical == "bottom" else height - 24 - size * 0.7
        layer.setFont("Helvetica", size)
        if horizontal == "left":
            layer.drawString(30, y, label)
        elif horizontal == "right":
            layer.drawRightString(width - 30, y, label)
        else:
            layer.drawCentredString(width / 2, y, label)

    return _stamp(inputs, out, options, "numbered", draw)


def organize(inputs, out, options):
    """order = '3,1r90,3': source page numbers in output order, optional extra rotation.
    Missing pages are deleted and repeated pages are duplicated."""
    reader = open_pdf(inputs[0])
    total = len(reader.pages)
    items = str(options.get("order") or "").split(",")
    if len(items) > get_settings().max_pages:
        raise ToolError("Too many pages selected.")
    writer = PdfWriter()
    for item in items:
        match = re.fullmatch(r"(\d{1,5})(?:r(90|180|270))?", item.strip())
        if not match or not 1 <= int(match[1]) <= total:
            raise ToolError("Keep at least one valid page.")
        page = writer.add_page(reader.pages[int(match[1]) - 1])
        if match[2]:
            page.rotate(int(match[2]))
    target = out / f"{inputs[0].stem}-organized.pdf"
    with target.open("wb") as handle:
        writer.write(handle)
    return Result(target)
