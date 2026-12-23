# Feature checklist

## Working tools (each has an automated API test that opens the output)

| Tool | Endpoint (POST) | Library | Known limitation |
|---|---|---|---|
| PDF to JPG | /api/v1/tools/pdf-to-jpg | PDFium + Pillow | - |
| PDF to PNG | /api/v1/tools/pdf-to-png | PDFium + Pillow | - |
| PDF to Word | /api/v1/tools/pdf-to-word | pdf2docx (PyMuPDF) | Complex layouts and fonts may differ. Scanned PDFs need OCR PDF. |
| PDF to Text | /api/v1/tools/pdf-to-txt | pypdf | Works on selectable text only. |
| Merge PDF | /api/v1/tools/merge-pdf | pypdf | - |
| Split PDF | /api/v1/tools/split-pdf | pypdf | - |
| Extract PDF Pages | /api/v1/tools/extract-pdf-pages | pypdf | - |
| Delete PDF Pages | /api/v1/tools/delete-pdf-pages | pypdf | - |
| Reorder PDF Pages | /api/v1/tools/reorder-pdf-pages | pypdf | - |
| Rotate PDF | /api/v1/tools/rotate-pdf | pypdf | - |
| Compress PDF | /api/v1/tools/compress-pdf | pikepdf + Pillow | Text-only PDFs are often already small and may not shrink. |
| Protect PDF | /api/v1/tools/protect-pdf | pypdf | - |
| Unlock PDF | /api/v1/tools/unlock-pdf | pikepdf | You must know the password. FILEQORA does not crack or bypass encryption. |
| Remove PDF Metadata | /api/v1/tools/remove-pdf-metadata | pikepdf | - |
| PDF Information | /api/v1/tools/pdf-info | pypdf | - |
| JPG to PDF | /api/v1/tools/jpg-to-pdf | Pillow + img2pdf | - |
| Word to PDF | /api/v1/tools/word-to-pdf | LibreOffice | Fonts not installed on the server may change the layout. |
| Excel to PDF | /api/v1/tools/excel-to-pdf | LibreOffice | Wide sheets may spill onto extra pages. Set the print area in Excel first. |
| PowerPoint to PDF | /api/v1/tools/powerpoint-to-pdf | LibreOffice | Animations are not preserved. Fonts not installed on the server may change the layout. |
| TXT to PDF | /api/v1/tools/txt-to-pdf | LibreOffice | - |
| RTF to PDF | /api/v1/tools/rtf-to-pdf | LibreOffice | Fonts not installed on the server may change the layout. |
| Excel to CSV | /api/v1/tools/excel-to-csv | openpyxl | Formatting and formulas are not kept. |
| CSV to Excel | /api/v1/tools/csv-to-excel | openpyxl | Values are stored as text. |
| JPG to PNG | /api/v1/tools/jpg-to-png | Pillow | - |
| PNG to JPG | /api/v1/tools/png-to-jpg | Pillow | - |
| JPG to WEBP | /api/v1/tools/jpg-to-webp | Pillow | - |
| PNG to WEBP | /api/v1/tools/png-to-webp | Pillow | - |
| WEBP to JPG | /api/v1/tools/webp-to-jpg | Pillow | - |
| WEBP to PNG | /api/v1/tools/webp-to-png | Pillow | - |
| BMP to JPG | /api/v1/tools/bmp-to-jpg | Pillow | - |
| TIFF to JPG | /api/v1/tools/tiff-to-jpg | Pillow | - |
| Image Compressor | /api/v1/tools/compress-image | Pillow | - |
| Image Resizer | /api/v1/tools/resize-image | Pillow | - |
| Image Rotator | /api/v1/tools/rotate-image | Pillow | - |
| Image Flipper | /api/v1/tools/flip-image | Pillow | - |
| OCR PDF | /api/v1/tools/ocr-pdf | Tesseract + PDFium + pypdf | Up to 50 pages. OCR results need proofreading. |
| OCR Image | /api/v1/tools/ocr-image | Tesseract + Pillow | Accuracy depends on image quality. |
| Add Watermark | /api/v1/tools/add-watermark | ReportLab + pypdf | Latin text only |
| Add Page Numbers | /api/v1/tools/add-page-numbers | ReportLab + pypdf | - |
| Organize PDF (thumbnails) | /api/v1/tools/organize-pdf | pdf.js (browser) + pypdf | Up to 300 pages |
| Image Cropper | /api/v1/tools/crop-image | Pillow | - |
| HEIC to JPG | /api/v1/tools/heic-to-jpg | pi-heif + Pillow | First image only |
| HEIC to PNG | /api/v1/tools/heic-to-png | pi-heif + Pillow | First image only |
| Image Background Color | /api/v1/tools/image-background-color | Pillow | Transparency only |
| Image DPI Changer | /api/v1/tools/image-dpi | Pillow | JPG is re-encoded |
| Image Metadata Viewer | /api/v1/tools/image-metadata | Pillow | - |
| Image to Base64 | /api/v1/tools/image-to-base64 | Python base64 | 10 MB limit |
| Base64 to Image | /api/v1/tools/base64-to-image | Pillow | Input is a .txt file |
| QR Code Generator | /api/v1/tools/qr-code-generator | segno | PNG, SVG or PDF |
| Photo & Signature Resizer | /api/v1/tools/photo-signature-resizer | Pillow | JPG output |
| Documents to One PDF | /api/v1/tools/documents-to-one-pdf | PDFium + Pillow + img2pdf | 20 pages; text not selectable |

## Not built yet (shown as 'Coming soon', no working button)

- [ ] PDF to Excel
- [ ] PDF to PowerPoint
- [ ] PDF to HTML
- [ ] PDF to PDF/A
- [ ] SVG to PNG
- [ ] HTML to PDF
- [ ] Excel to JPG
- [ ] Excel to HTML
- [ ] Word to JPG
- [ ] Word to TXT
- [ ] DOCX to HTML
- [ ] PowerPoint to Images
- [ ] Crop PDF
- [ ] Add PDF Pages
- [ ] Remove Blank Pages
- [ ] Add Text to PDF
- [ ] Add Image to PDF
- [ ] Remove Watermark
- [ ] Add Header and Footer
- [ ] Annotate PDF
- [ ] Highlight PDF Text
- [ ] Resize PDF Page
- [ ] A4 to A3
- [ ] A3 to A4
- [ ] Grayscale PDF
- [ ] Sign PDF
- [ ] Redact PDF
- [ ] PDF Metadata Editor
- [ ] Extract Images from PDF
- [ ] Compare PDFs
- [ ] Repair PDF
- [ ] Document Metadata Viewer

## Platform
- [x] Homepage, navigation, footer, search, category filters, dark mode
- [x] Upload/processing progress, validation, timeouts, rate limit, auto-cleanup
- [x] Per-tool SEO pages, sitemap, robots, structured data
- [x] Docker files (not yet built/run)
- [ ] Admin dashboard
- [x] Visual thumbnail page organiser
- [ ] Redis queue (only needed for multiple servers)
- [ ] Social preview (Open Graph) image
- [ ] Frontend unit tests
