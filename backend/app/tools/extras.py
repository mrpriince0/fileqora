"""Crop, background colour, DPI, metadata, Base64 and QR codes."""
import base64
import binascii
import re
from pathlib import Path

import segno
from PIL import ExifTags, Image, ImageColor

from ..core.errors import ToolError
from .common import Result, int_option
from .image import FORMATS, load, save


def _ext(path: Path) -> str:
    return path.suffix.lstrip(".")


def crop(inputs, out, options):
    """x, y, w, h are percentages of the picture as the user sees it."""
    try:
        x, y, w, h = (float(options[k]) for k in ("x", "y", "w", "h"))
    except (KeyError, TypeError, ValueError) as exc:
        raise ToolError("Select the area to keep.") from exc
    if not (0 <= x < 100 and 0 <= y < 100 and 0 < w <= 100 - x + 0.01 and 0 < h <= 100 - y + 0.01):
        raise ToolError("The selected area is outside the image.")
    image = load(inputs[0])
    left, top = round(image.width * x / 100), round(image.height * y / 100)
    right = min(image.width, max(left + 1, round(image.width * (x + w) / 100)))
    bottom = min(image.height, max(top + 1, round(image.height * (y + h) / 100)))
    fmt = _ext(inputs[0])
    return Result(save(image.crop((left, top, right, bottom)), out / f"{inputs[0].stem}-cropped.{fmt}", fmt, 95))


def background(inputs, out, options):
    color = str(options.get("color") or "#ffffff")
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
        raise ToolError("Choose a valid colour.")
    image = load(inputs[0]).convert("RGBA")
    if image.getchannel("A").getextrema()[0] == 255:
        raise ToolError("This image has no transparent areas to fill.")
    canvas = Image.new("RGBA", image.size, ImageColor.getrgb(color) + (255,))
    canvas.alpha_composite(image)
    fmt = _ext(inputs[0])
    return Result(save(canvas.convert("RGB"), out / f"{inputs[0].stem}-background.{fmt}", fmt, 95))


def change_dpi(inputs, out, options):
    dpi = int_option(options, "dpi", 300, 30, 2400)
    fmt = _ext(inputs[0])
    image = load(inputs[0])
    target = out / f"{inputs[0].stem}-{dpi}dpi.{fmt}"
    if fmt == "jpg":
        image.convert("RGB").save(target, "JPEG", quality=95, dpi=(dpi, dpi))
    else:
        image.save(target, "PNG", dpi=(dpi, dpi))
    return Result(target, "Only the print resolution changes. The number of pixels stays the same.")


def metadata(inputs, out, options):
    load(inputs[0])  # enforces size limits and rejects corrupt files
    with Image.open(inputs[0]) as image:
        lines = [f"Format: {image.format}", f"Size: {image.width} x {image.height} px", f"Colour mode: {image.mode}"]
        if "dpi" in image.info:
            lines.append("DPI: " + " x ".join(f"{float(v):.0f}" for v in image.info["dpi"]))
        exif = image.getexif()
        tags = dict(exif)
        tags.update(exif.get_ifd(ExifTags.IFD.Exif))
        for tag, value in tags.items():
            if not isinstance(value, bytes) and tag not in (ExifTags.IFD.Exif, ExifTags.IFD.GPSInfo):
                lines.append(f"{ExifTags.TAGS.get(tag, tag)}: {str(value)[:200]}")
        has_location = bool(exif.get_ifd(ExifTags.IFD.GPSInfo))
        lines.append(f"GPS location stored: {'yes' if has_location else 'no'}")
    target = out / f"{inputs[0].stem}-metadata.txt"
    target.write_text("\n".join(lines), encoding="utf-8")
    return Result(target, "This photo contains GPS location data." if has_location else None)


def to_base64(inputs, out, options):
    load(inputs[0])
    if inputs[0].stat().st_size > 10 * 1024 * 1024:
        raise ToolError("Base64 conversion is limited to 10 MB images.")
    mime = {"jpg": "jpeg"}.get(_ext(inputs[0]), _ext(inputs[0]))
    target = out / f"{inputs[0].stem}-base64.txt"
    target.write_text(f"data:image/{mime};base64," + base64.b64encode(inputs[0].read_bytes()).decode("ascii"))
    return Result(target)


def from_base64(inputs, out, options):
    text = inputs[0].read_text(encoding="utf-8", errors="ignore").strip()
    text = re.sub(r"^data:image/[\w.+-]+;base64,", "", text)
    try:
        data = base64.b64decode("".join(text.split()), validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ToolError("The file does not contain valid Base64 text.") from exc
    raw = out / "_decoded"
    raw.write_bytes(data)
    image = load(raw)  # decoded bytes are only trusted once Pillow can read them
    fmt = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}.get(Image.open(raw).format)
    raw.unlink()
    if fmt not in FORMATS:
        raise ToolError("Only JPG, PNG and WEBP images are supported.")
    return Result(save(image, out / f"decoded.{fmt}", fmt, 95))


def qr_code(inputs, out, options):
    text = str(options.get("text") or "").strip()
    if not 1 <= len(text) <= 1000:
        raise ToolError("Enter 1-1000 characters.")
    fmt = options.get("format") or "png"
    if fmt not in ("png", "svg", "pdf"):
        raise ToolError("Unknown output format.")
    scale = int_option(options, "scale", 10, 4, 30)
    target = out / f"qr-code.{fmt}"
    try:
        segno.make(text, error="m", micro=False).save(str(target), scale=scale, border=4)
    except segno.DataOverflowError as exc:
        raise ToolError("That text is too long for a QR code.") from exc
    return Result(target)
