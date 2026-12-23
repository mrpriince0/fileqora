"""LibreOffice headless conversions plus spreadsheet <-> CSV."""
import csv
import datetime
import shutil
import subprocess
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.cell import WriteOnlyCell

from ..core.errors import ToolError
from .common import Result, bundle

MAC_SOFFICE = "/Applications/LibreOffice.app/Contents/MacOS/soffice"


def find_soffice() -> str:
    path = shutil.which("soffice") or shutil.which("libreoffice") or (MAC_SOFFICE if Path(MAC_SOFFICE).exists() else None)
    if not path:
        raise ToolError("LibreOffice is not installed on the server.")
    return path


def to_pdf(inputs, out, options):
    source = inputs[0]
    profile = out.parent / "lo-profile"  # private profile allows parallel jobs
    command = [find_soffice(), f"-env:UserInstallation={profile.as_uri()}", "--headless",
               "--norestore", "--convert-to", "pdf", "--outdir", str(out)]
    if source.suffix == ".txt":
        command.append("--infilter=Text (encoded):UTF8")
    subprocess.run([*command, str(source)], check=False, capture_output=True)
    shutil.rmtree(profile, ignore_errors=True)
    target = out / f"{source.stem}.pdf"
    if not target.is_file() or target.stat().st_size == 0:
        raise ToolError("LibreOffice could not convert this file. It may be corrupted or protected.")
    note = None if source.suffix == ".txt" else "Fonts missing on the server may change line breaks and layout."
    return Result(target, note)


def excel_to_csv(inputs, out, options):
    try:
        workbook = load_workbook(inputs[0], read_only=True, data_only=True)
    except Exception as exc:
        raise ToolError("The workbook is corrupted or protected.") from exc
    files, cells = [], 0
    for number, sheet in enumerate(workbook.worksheets, 1):
        target = out / f"{inputs[0].stem}-sheet{number}.csv"
        with target.open("w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.writer(handle)
            for row in sheet.iter_rows(values_only=True):
                cells += len(row)
                if cells > 2_000_000:
                    raise ToolError("The workbook is too large (over 2 million cells).")
                writer.writerow([_safe_cell(v) for v in row])
        files.append(target)
    result = bundle(files, out, f"{inputs[0].stem}-csv")
    result.note = "Formulas export their last saved values. Formatting is not kept in CSV."
    return result


def _safe_cell(value):
    """Neutralise CSV formula injection for text cells."""
    if isinstance(value, datetime.datetime):
        return value.isoformat(sep=" ")
    if isinstance(value, str) and value.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + value
    return "" if value is None else value


def csv_to_excel(inputs, out, options):
    workbook = Workbook(write_only=True)
    sheet = workbook.create_sheet("Data")
    cells = 0
    try:
        with inputs[0].open(newline="", encoding="utf-8-sig") as handle:
            for row in csv.reader(handle):
                cells += len(row)
                if cells > 1_000_000:
                    raise ToolError("The CSV is too large (over 1 million cells).")
                out_row = []
                for value in row:
                    cell = WriteOnlyCell(sheet, value=value)
                    cell.data_type = "s"  # keep as text: no formulas, no lost leading zeros
                    out_row.append(cell)
                sheet.append(out_row)
    except UnicodeDecodeError as exc:
        raise ToolError("Save the CSV with UTF-8 encoding and try again.") from exc
    target = out / f"{inputs[0].stem}.xlsx"
    workbook.save(target)
    return Result(target, "Values are stored as text to preserve them exactly.")
