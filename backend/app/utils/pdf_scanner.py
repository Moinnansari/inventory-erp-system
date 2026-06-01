from pathlib import Path

from app.core.config import get_settings


def scan_invoice_pdfs(root: Path | None = None) -> list[Path]:
    """Recursively discover all PDF invoices under the inward shipments root."""
    base = root or get_settings().invoices_path
    if not base.exists():
        return []

    pdfs: list[Path] = []
    for path in sorted(base.rglob("*.pdf")):
        if path.is_file():
            pdfs.append(path.resolve())
    for path in sorted(base.rglob("*.PDF")):
        if path.is_file() and path not in pdfs:
            pdfs.append(path.resolve())
    return pdfs


def shipment_folder_for(pdf_path: Path, root: Path | None = None) -> str | None:
    base = root or get_settings().invoices_path
    try:
        rel = pdf_path.relative_to(base)
        parts = rel.parts
        if len(parts) > 1:
            return parts[0]
        return None
    except ValueError:
        return None
