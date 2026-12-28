import csv
import io
import json
import zipfile
from pathlib import Path

import openpyxl
import pytest
from docx import Document
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas

from app.tools.registry import HANDLERS


def dump(save) -> bytes:
    buffer = io.BytesIO()
    save(buffer)
    return buffer.getvalue()


def make_pdf(pages=3) -> bytes:
    buffer = io.BytesIO()
    doc = canvas.Canvas(buffer)
    for n in range(1, pages + 1):
        doc.drawString(72, 750, f"Hello FILEQORA page {n}")
        doc.showPage()
    doc.save()
    return buffer.getvalue()


def make_image(fmt="JPEG", size=(400, 300)) -> bytes:
    image = Image.new("RGB", size, "white")
    ImageDraw.Draw(image).rectangle((50, 50, 200, 200), fill="navy")
    return dump(lambda b: image.save(b, fmt))


def make_text_image() -> bytes:
    image = Image.new("RGB", (900, 200), "white")
    ImageDraw.Draw(image).text((40, 60), "HELLO FILEQORA 2026", fill="black", font=ImageFont.load_default(64))
    return dump(lambda b: image.save(b, "PNG"))


def make_docx() -> bytes:
    doc = Document()
    doc.add_heading("Report", 0)
    doc.add_paragraph("Hello FILEQORA from Word")
    return dump(doc.save)


def make_xlsx() -> bytes:
    book = openpyxl.Workbook()
    book.active.append(["name", "score"])
    book.active.append(["=cmd", 91])
    book.active["A2"].data_type = "s"
    return dump(book.save)


def make_pptx() -> bytes:
    deck = Presentation()
    deck.slides.add_slide(deck.slide_layouts[0]).shapes.title.text = "Hello FILEQORA"
    return dump(deck.save)


def pages(data: bytes) -> int:
    return len(PdfReader(io.BytesIO(data)).pages)


def text(data: bytes) -> str:
    return " ".join(p.extract_text() for p in PdfReader(io.BytesIO(data)).pages)


def image_of(data: bytes) -> Image.Image:
    image = Image.open(io.BytesIO(data))
    image.load()
    return image


def members(data: bytes) -> list[bytes]:
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        return [archive.read(n) for n in archive.namelist()]


PDF = ("sample.pdf", make_pdf())


@pytest.mark.parametrize("slug,fmt", [("pdf-to-jpg", "JPEG"), ("pdf-to-png", "PNG")])
def test_pdf_to_images(run, slug, fmt):
    _, data = run(slug, [PDF])
    images = [image_of(m) for m in members(data)]
    assert len(images) == 3 and all(i.format == fmt for i in images)


def test_pdf_to_word(run):
    _, data = run("pdf-to-word", [PDF])
    assert "Hello FILEQORA page 1" in " ".join(p.text for p in Document(io.BytesIO(data)).paragraphs)


def test_pdf_text_and_info(run):
    assert b"page 3" in run("pdf-to-txt", [PDF])[1]
    assert b"Pages: 3" in run("pdf-info", [PDF])[1]


def test_merge_split(run):
    assert pages(run("merge-pdf", [PDF, PDF])[1]) == 6
    assert [pages(m) for m in members(run("split-pdf", [PDF])[1])] == [1, 1, 1]
    assert [pages(m) for m in members(run("split-pdf", [PDF], '{"ranges":"1-2;3"}')[1])] == [2, 1]


def test_organise(run):
    assert pages(run("extract-pdf-pages", [PDF], '{"pages":"3,1"}')[1]) == 2
    assert "page 2" not in text(run("delete-pdf-pages", [PDF], '{"pages":"2"}')[1])
    assert text(run("reorder-pdf-pages", [PDF], '{"order":"3-1"}')[1]).index("page 3") < 20
    data = run("rotate-pdf", [PDF], '{"angle":90}')[1]
    assert PdfReader(io.BytesIO(data)).pages[0].rotation == 90


def test_compress(run):
    noisy = Image.effect_noise((2000, 2000), 60).convert("RGB")
    jpeg = dump(lambda b: noisy.save(b, "JPEG", quality=98))
    source = dump(lambda b: __import__("img2pdf").convert(jpeg, outputstream=b))
    _, data = run("compress-pdf", [("big.pdf", source)], '{"level":"high"}')
    assert len(data) < len(source) / 2 and pages(data) == 1


def test_security(run):
    _, locked = run("protect-pdf", [PDF], '{"password":"s3cret!"}')
    assert PdfReader(io.BytesIO(locked)).is_encrypted
    assert run("unlock-pdf", [("a.pdf", locked)], '{"password":"wrong1"}', expect="failed") == "Incorrect password."
    _, unlocked = run("unlock-pdf", [("a.pdf", locked)], '{"password":"s3cret!"}')
    assert not PdfReader(io.BytesIO(unlocked)).is_encrypted
    assert not PdfReader(io.BytesIO(run("remove-pdf-metadata", [PDF])[1])).metadata


def test_images_to_pdf(run):
    _, data = run("jpg-to-pdf", [("a.jpg", make_image()), ("b.png", make_image("PNG"))], '{"page_size":"a4"}')
    assert pages(data) == 2


@pytest.mark.parametrize("slug,name,maker,source,target", [
    ("word-to-pdf", "a.docx", make_docx, "docx", "Hello FILEQORA from Word"),
    ("excel-to-pdf", "a.xlsx", make_xlsx, "xlsx", "score"),
    ("powerpoint-to-pdf", "a.pptx", make_pptx, "pptx", "Hello FILEQORA"),
    ("txt-to-pdf", "a.txt", lambda: "Hello नमस्ते".encode(), "txt", "Hello"),
    ("rtf-to-pdf", "a.rtf", lambda: rb"{\rtf1\ansi Hello RTF}", "rtf", "Hello RTF"),
])
def test_office_to_pdf(run, slug, name, maker, source, target):
    assert target in text(run(slug, [(name, maker())])[1])


def test_spreadsheets(run):
    rows = list(csv.reader(io.StringIO(run("excel-to-csv", [("a.xlsx", make_xlsx())])[1].decode("utf-8-sig"))))
    assert rows[1] == ["'=cmd", "91"]
    _, data = run("csv-to-excel", [("a.csv", b"id,formula\n007,=1+1\n")])
    sheet = openpyxl.load_workbook(io.BytesIO(data)).active
    assert [c.value for c in sheet[2]] == ["007", "=1+1"] and sheet["B2"].data_type == "s"


@pytest.mark.parametrize("slug,ext,source,target", [
    ("jpg-to-png", "jpg", "JPEG", "PNG"), ("png-to-jpg", "png", "PNG", "JPEG"),
    ("jpg-to-webp", "jpg", "JPEG", "WEBP"), ("png-to-webp", "png", "PNG", "WEBP"),
    ("webp-to-jpg", "webp", "WEBP", "JPEG"), ("webp-to-png", "webp", "WEBP", "PNG"),
    ("bmp-to-jpg", "bmp", "BMP", "JPEG"), ("tiff-to-jpg", "tiff", "TIFF", "JPEG"),
])
def test_image_conversion(run, slug, ext, source, target):
    assert image_of(run(slug, [(f"a.{ext}", make_image(source))])[1]).format == target


def test_image_tools(run):
    source = ("a.jpg", make_image())
    assert image_of(run("resize-image", [source], '{"width":200}')[1]).size == (200, 150)
    assert image_of(run("rotate-image", [source])[1]).size == (300, 400)
    assert image_of(run("flip-image", [source])[1]).size == (400, 300)
    assert len(run("compress-image", [source], '{"quality":20}')[1]) <= len(source[1])


def test_ocr(run):
    assert b"FILEQORA" in run("ocr-image", [("t.png", make_text_image())])[1].upper()
    source = dump(lambda b: image_of(make_text_image()).save(b, "PDF", resolution=100))
    assert "FILEQORA" in text(run("ocr-pdf", [("s.pdf", source)])[1]).upper()


def test_rejects_bad_input(run):
    run("merge-pdf", [PDF], expect="rejected")  # too few files
    run("pdf-to-jpg", [("evil.pdf", b"MZ not a pdf")], expect="rejected")
    run("pdf-to-jpg", [("a.exe", b"%PDF-1.4")], expect="rejected")
    run("pdf-to-jpg", [("big.pdf", b"%PDF-" + b"0" * 6_000_000)], expect="rejected")
    run("pdf-to-jpg", [("broken.pdf", b"%PDF-1.7 garbage")], expect="failed")
    blank = PdfWriter()
    blank.add_blank_page(200, 200)
    run("pdf-to-txt", [("b.pdf", dump(blank.write))], expect="failed")


def test_rejects_external_links_in_documents(run):
    buffer = io.BytesIO(make_docx())
    with zipfile.ZipFile(buffer, "a") as archive:
        archive.writestr("word/_rels/x.xml.rels",
                         '<Relationships><Relationship Type="x/image" Target="http://169.254.169.254/" '
                         'TargetMode="External"/></Relationships>')
    assert "externally linked" in run("word-to-pdf", [("a.docx", buffer.getvalue())], expect="rejected")


def test_traversal_filename_and_token(client, run):
    name, _ = run("pdf-to-txt", [("../../etc/passwd.pdf", make_pdf(1))])
    assert name == "passwd.txt"
    job = client.post("/api/v1/tools/pdf-info", files=[("files", PDF)]).json()
    assert client.get(f"/api/v1/jobs/{job['job_id']}", params={"token": "nope"}).status_code == 404


def test_catalogue_matches_handlers():
    catalogue = Path(__file__).parents[2] / "frontend/src/data/tools.json"
    if catalogue.exists():
        live = {t["slug"] for t in json.loads(catalogue.read_text())["tools"] if t.get("live")}
        assert live == set(HANDLERS)


def test_watermark(run):
    _, data = run("add-watermark", [PDF], '{"text":"SECRET","pages":"2"}')
    out = [p.extract_text() for p in PdfReader(io.BytesIO(data)).pages]
    assert ["SECRET" in t for t in out] == [False, True, False] and "page 2" in out[1]
    assert "Western" in run("add-watermark", [PDF], '{"text":"नमस्ते"}', expect="failed")


def test_page_numbers(run):
    _, data = run("add-page-numbers", [PDF], '{"style":"n-of-total","start":5}')
    out = [p.extract_text() for p in PdfReader(io.BytesIO(data)).pages]
    assert "5 / 7" in out[0] and "7 / 7" in out[2]


def test_page_numbers_on_rotated_page_land_at_visible_bottom(run):
    import pypdfium2 as pdfium

    writer = PdfWriter()
    writer.add_blank_page(400, 600).rotate(90)
    _, data = run("add-page-numbers", [("r.pdf", dump(writer.write))], '{"size":36}')
    image = pdfium.PdfDocument(data)[0].render(scale=1).to_pil().convert("L")
    assert image.size == (600, 400)
    left, top, right, bottom = image.point(lambda v: 255 if v < 128 else 0).getbbox()
    assert top > 330 and 270 < (left + right) / 2 < 330


def test_organize(run):
    _, data = run("organize-pdf", [PDF], '{"order":"3,1r90,3"}')
    out = PdfReader(io.BytesIO(data)).pages
    assert [p.extract_text().strip()[-1] for p in out] == ["3", "1", "3"]
    assert [p.rotation for p in out] == [0, 90, 0]
    run("organize-pdf", [PDF], '{"order":"9"}', expect="failed")


def test_crop_and_dpi(run):
    source = ("a.jpg", make_image())
    assert image_of(run("crop-image", [source], '{"x":25,"y":0,"w":50,"h":50}')[1]).size == (200, 150)
    run("crop-image", [source], '{"x":90,"y":0,"w":50,"h":50}', expect="failed")
    assert round(image_of(run("image-dpi", [source], '{"dpi":300}')[1]).info["dpi"][0]) == 300
    assert b"Size: 400 x 300" in run("image-metadata", [source])[1]


def test_background_colour(run):
    clear = Image.new("RGBA", (20, 20), (0, 0, 0, 0))
    _, data = run("image-background-color", [("a.png", dump(lambda b: clear.save(b, "PNG")))], '{"color":"#ff0000"}')
    assert image_of(data).convert("RGB").getpixel((5, 5)) == (255, 0, 0)


def test_base64_round_trip(run):
    original = make_image("PNG")
    _, encoded = run("image-to-base64", [("a.png", original)])
    _, decoded = run("base64-to-image", [("a.txt", encoded)])
    assert image_of(decoded).format == "PNG" and image_of(decoded).size == (400, 300)
    run("base64-to-image", [("a.txt", b"not base64!!")], expect="failed")


@pytest.mark.parametrize("slug,fmt", [("heic-to-jpg", "JPEG"), ("heic-to-png", "PNG")])
def test_heic(run, slug, fmt):
    pillow_heif = pytest.importorskip("pillow_heif")
    source = dump(lambda b: pillow_heif.from_pillow(Image.new("RGB", (64, 48), "navy")).save(b))
    result = image_of(run(slug, [("IMG_1.HEIC", source)])[1])
    assert result.format == fmt and result.size == (64, 48)


def test_qr_code(client, run):
    import cv2
    import numpy

    _, data = run("qr-code-generator", [], '{"text":"https://example.com/fileqora"}')
    decoded = cv2.QRCodeDetector().detectAndDecode(numpy.array(image_of(data).convert("L")))[0]
    assert decoded == "https://example.com/fileqora"
    assert run("qr-code-generator", [], '{"text":"x","format":"pdf"}')[1].startswith(b"%PDF")
    assert b"<svg" in run("qr-code-generator", [], '{"text":"x","format":"svg"}')[1]


def test_photo_resizer_hits_size_window(run):
    noisy = dump(lambda b: Image.effect_noise((900, 1100), 70).convert("RGB").save(b, "JPEG", quality=95))
    _, data = run("photo-signature-resizer", [("p.jpg", noisy)],
                  '{"width":200,"height":230,"min_kb":20,"max_kb":50}')
    assert image_of(data).size == (200, 230) and 20 * 1024 <= len(data) <= 50 * 1024


def test_photo_resizer_pads_small_files(run):
    _, data = run("photo-signature-resizer", [("s.png", make_image("PNG"))],
                  '{"width":140,"height":60,"min_kb":10,"max_kb":20,"fit":"pad","x":0,"y":0,"w":50,"h":50}')
    assert image_of(data).size == (140, 60) and 10 * 1024 <= len(data) <= 20 * 1024


def test_documents_to_one_pdf(run):
    noisy = dump(lambda b: Image.effect_noise((1600, 2200), 50).convert("RGB").save(b, "JPEG", quality=95))
    _, data = run("documents-to-one-pdf", [("a.jpg", noisy), PDF], '{"max_kb":600}')
    assert pages(data) == 4 and len(data) <= 600 * 1024
    assert "Raise the KB" in run("documents-to-one-pdf", [("a.jpg", noisy)] * 2, '{"max_kb":50}', expect="failed")


@pytest.mark.parametrize("unit,width,height,dpi,size", [
    ("cm", 3.5, 4.5, 200, (276, 354)), ("mm", 35, 45, 200, (276, 354)), ("inch", 2, 1, 100, (200, 100)),
])
def test_photo_resizer_units(run, unit, width, height, dpi, size):
    options = json.dumps({"unit": unit, "width": width, "height": height, "dpi": dpi, "max_kb": 200})
    assert image_of(run("photo-signature-resizer", [("p.jpg", make_image())], options)[1]).size == size


def test_photo_resizer_rejects_bad_unit_size(run):
    source = [("p.jpg", make_image())]
    assert "between 20 and 4000" in run("photo-signature-resizer", source, '{"unit":"inch","width":200}', expect="failed")
    run("photo-signature-resizer", source, '{"unit":"feet"}', expect="failed")


def _docx_with_rels(rels: bytes) -> bytes:
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as archive:
        archive.writestr("word/document.xml", "<x/>")
        archive.writestr("word/_rels/document.xml.rels", rels)
    return out.getvalue()


def test_hidden_external_links_rejected(run):
    rel = ('<Relationships><Relationship Id="a" Type="http://x/image" Target="http://127.0.0.1/a" '
           'TargetMode="{}"/></Relationships>')
    for data in (rel.format("&#69;xternal").encode(), rel.format("External").encode("utf-16"),
                 rel.format("External").replace("http://x/image", "x").encode()):
        run("word-to-pdf", [("a.docx", _docx_with_rels(data))], expect="rejected")


def test_api_docs_are_private(client):
    for path in ("/docs", "/redoc", "/openapi.json"):
        assert client.get(path).status_code == 404


def test_deeply_nested_options_rejected(client):
    response = client.post("/api/v1/tools/merge-pdf", data={"options": "[" * 3000})
    assert response.status_code == 422
