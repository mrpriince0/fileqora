# Dependency licences (check again before commercial launch; this is not legal advice)
| Component | Licence | Note |
|---|---|---|
| FastAPI, pydantic-settings, openpyxl, pdf2docx | MIT | |
| uvicorn, pypdf, pypdfium2 | BSD / Apache-2.0 | |
| Pillow | MIT-CMU | |
| python-multipart, Tesseract | Apache-2.0 | |
| pikepdf, LibreOffice | MPL-2.0 | |
| img2pdf | LGPL-3.0 | |
| **PyMuPDF (required by pdf2docx)** | **AGPL-3.0 or paid Artifex licence** | See below |
| Next.js, React, Tailwind | MIT | |
| pi-heif (uses libheif / libde265) | BSD-3 wrapper, LGPL libraries | decode only; HEVC may carry patent fees commercially |
| segno | BSD | QR codes |
| pdf.js (pdfjs-dist) | Apache-2.0 | page thumbnails |
| ReportLab (open-source toolkit) | BSD | watermark, page numbers |
| Lucide | ISC | |

**Important:** only "PDF to Word" needs PyMuPDF. AGPL obliges a network service to offer its source
code. Either publish your source under AGPL, buy an Artifex licence, or set
`ENABLE_PDF_TO_WORD=false` and remove `pdf2docx` from requirements.txt.
(If you remove it, also set `"live": false` for pdf-to-word in tools.json and delete its registry line.)
