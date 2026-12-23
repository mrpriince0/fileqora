from pathlib import Path

import img2pdf
import pi_heif
from PIL import Image, ImageOps

from ..core.config import get_settings
from ..core.errors import ToolError
from .common import Result, bundle, int_option

pi_heif.register_heif_opener()  # decode-only HEIC support
FORMATS = {"jpg": "JPEG", "png": "PNG", "webp": "WEBP"}
INPUTS = ("jpg", "png", "webp")


def load(path: Path) -> Image.Image:
    try:
        image = Image.open(path)
        if image.width * image.height > get_settings().max_image_megapixels * 1_000_000:
            raise ToolError(f"Images are limited to {get_settings().max_image_megapixels} megapixels.")
        image.load()
    except ToolError:
        raise
    except Exception as exc:
        raise ToolError("The image is corrupted or unsupported.") from exc
    return ImageOps.exif_transpose(image)


def save(image: Image.Image, target: Path, fmt: str, quality: int = 90) -> Path:
    if fmt == "jpg" and image.mode != "RGB":
        rgba = image.convert("RGBA")
        image = Image.new("RGB", rgba.size, "white")
        image.paste(rgba, mask=rgba.getchannel("A"))
    if fmt == "png":
        image.save(target, "PNG", optimize=True)
    else:
        image.save(target, FORMATS[fmt], quality=quality)
    return target


def converter(fmt: str):
    def run(inputs, out, options):
        files = []
        for index, path in enumerate(inputs):
            image = load(path)
            name = f"{path.stem}.{fmt}" if len(inputs) == 1 else f"{path.stem}-{index + 1}.{fmt}"
            files.append(save(image, out / name, fmt))
        result = bundle(files, out, "converted-images")
        if fmt == "jpg":
            result.note = "Transparent areas become white. Only the first frame of multi-page files is used."
        return result
    return run


def compress(inputs, out, options):
    quality = int_option(options, "quality", 70, 10, 95)
    files = []
    for index, path in enumerate(inputs):
        fmt = "jpg" if path.suffix == ".jpg" else path.suffix.lstrip(".")
        image = load(path)
        if fmt == "png":  # lossy palette quantisation is what actually shrinks PNGs
            image = image.convert("RGBA").quantize(colors=max(16, quality * 256 // 100), method=Image.Quantize.FASTOCTREE)
        target = save(image, out / f"{path.stem}-compressed-{index + 1}.{fmt}", fmt, quality)
        if target.stat().st_size >= path.stat().st_size:
            target.write_bytes(path.read_bytes())
        files.append(target)
    return bundle(files, out, "compressed-images")


def resize(inputs, out, options):
    width = int_option(options, "width", 0, 0, 12000)
    height = int_option(options, "height", 0, 0, 12000)
    if not width and not height:
        raise ToolError("Enter a width, a height, or both.")
    keep = bool(options.get("keep_aspect", True))
    requested = options.get("format") or "original"
    if requested not in ("original", *FORMATS):
        raise ToolError("Unknown output format.")
    files = []
    for index, path in enumerate(inputs):
        image = load(path)
        w = width or round(image.width * height / image.height)
        h = height or round(image.height * width / image.width)
        if keep and width and height:
            ratio = min(width / image.width, height / image.height)
            w, h = round(image.width * ratio), round(image.height * ratio)
        if w * h > get_settings().max_image_megapixels * 1_000_000:
            raise ToolError("The requested size is too large.")
        fmt = path.suffix.lstrip(".") if requested == "original" else requested
        resized = image.convert("RGBA" if "A" in image.getbands() or image.mode == "P" else "RGB")
        resized = resized.resize((max(w, 1), max(h, 1)), Image.Resampling.LANCZOS)
        files.append(save(resized, out / f"{path.stem}-{w}x{h}-{index + 1}.{fmt}", fmt))
    return bundle(files, out, "resized-images")


def rotate(inputs, out, options):
    angle = int_option(options, "angle", 90, 90, 270)
    fmt = inputs[0].suffix.lstrip(".")
    image = load(inputs[0]).rotate(-angle, expand=True)
    return Result(save(image, out / f"{inputs[0].stem}-rotated.{fmt}", fmt))


def flip(inputs, out, options):
    fmt = inputs[0].suffix.lstrip(".")
    image = load(inputs[0])
    image = ImageOps.flip(image) if options.get("direction") == "vertical" else ImageOps.mirror(image)
    return Result(save(image, out / f"{inputs[0].stem}-flipped.{fmt}", fmt))


def to_pdf(inputs, out, options):
    pages = []
    for index, path in enumerate(inputs):
        image = load(path)  # validates, applies EXIF rotation, flattens alpha
        pages.append(str(save(image, out / f"_page{index}.jpg", "jpg", 95)))
    layout = img2pdf.default_layout_fun
    if options.get("page_size") == "a4":
        layout = img2pdf.get_layout_fun((img2pdf.mm_to_pt(210), img2pdf.mm_to_pt(297)))
    target = out / "images.pdf"
    target.write_bytes(img2pdf.convert(pages, layout_fun=layout, rotation=img2pdf.Rotation.ifvalid))
    for page in pages:
        Path(page).unlink()
    return Result(target)
