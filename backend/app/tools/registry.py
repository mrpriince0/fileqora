"""slug -> handler. To add a tool: write a function, register it here, add it to tools.json."""
from . import edit, image, ocr, office, pdf
from .common import Tool

PDF = ("pdf",)
RASTER = ("jpg", "png", "webp", "bmp", "tiff")

HANDLERS: dict[str, Tool] = {
    "pdf-to-jpg": Tool(pdf.pdf_to_jpg, PDF),
    "pdf-to-png": Tool(pdf.pdf_to_png, PDF),
    "pdf-to-word": Tool(pdf.to_word, PDF),
    "pdf-to-txt": Tool(pdf.to_text, PDF),
    "merge-pdf": Tool(pdf.merge, PDF, min_files=2, max_files=20),
    "split-pdf": Tool(pdf.split, PDF),
    "extract-pdf-pages": Tool(pdf.extract_pages, PDF),
    "delete-pdf-pages": Tool(pdf.delete_pages, PDF),
    "reorder-pdf-pages": Tool(pdf.reorder_pages, PDF),
    "rotate-pdf": Tool(pdf.rotate, PDF),
    "add-watermark": Tool(edit.watermark, PDF),
    "add-page-numbers": Tool(edit.page_numbers, PDF),
    "organize-pdf": Tool(edit.organize, PDF),
    "compress-pdf": Tool(pdf.compress, PDF),
    "protect-pdf": Tool(pdf.protect, PDF),
    "unlock-pdf": Tool(pdf.unlock, PDF),
    "remove-pdf-metadata": Tool(pdf.remove_metadata, PDF),
    "pdf-info": Tool(pdf.info, PDF),
    "jpg-to-pdf": Tool(image.to_pdf, RASTER, max_files=20),
    "word-to-pdf": Tool(office.to_pdf, ("docx", "doc")),
    "excel-to-pdf": Tool(office.to_pdf, ("xlsx", "xls")),
    "powerpoint-to-pdf": Tool(office.to_pdf, ("pptx", "ppt")),
    "txt-to-pdf": Tool(office.to_pdf, ("txt",)),
    "rtf-to-pdf": Tool(office.to_pdf, ("rtf",)),
    "excel-to-csv": Tool(office.excel_to_csv, ("xlsx",)),
    "csv-to-excel": Tool(office.csv_to_excel, ("csv",)),
    "jpg-to-png": Tool(image.converter("png"), ("jpg",), max_files=20),
    "png-to-jpg": Tool(image.converter("jpg"), ("png",), max_files=20),
    "jpg-to-webp": Tool(image.converter("webp"), ("jpg",), max_files=20),
    "png-to-webp": Tool(image.converter("webp"), ("png",), max_files=20),
    "webp-to-jpg": Tool(image.converter("jpg"), ("webp",), max_files=20),
    "webp-to-png": Tool(image.converter("png"), ("webp",), max_files=20),
    "bmp-to-jpg": Tool(image.converter("jpg"), ("bmp",), max_files=20),
    "tiff-to-jpg": Tool(image.converter("jpg"), ("tiff",), max_files=20),
    "compress-image": Tool(image.compress, image.INPUTS, max_files=20),
    "resize-image": Tool(image.resize, image.INPUTS, max_files=20),
    "rotate-image": Tool(image.rotate, image.INPUTS),
    "flip-image": Tool(image.flip, image.INPUTS),
    "ocr-image": Tool(ocr.ocr_image, RASTER),
    "ocr-pdf": Tool(ocr.ocr_pdf, PDF),
}
