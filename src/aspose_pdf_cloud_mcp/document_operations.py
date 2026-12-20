"""PDF merge, split, and conversion operations."""

from pathlib import PurePosixPath
from typing import Any

from asposepdfcloud import DocFormat

from ._operation_core import (
    _api_and_config,
    _call_api,
    _remote_folder,
    _remote_path,
    _storage,
    convert_pdf_to_pdfa,
    format_pdfa_version,
    list_pdfa_versions,
    merge_pdfs,
    normalize_pdfa_version,
    split_pdf,
    supported_pdfa_versions,
    to_plain_data,
)
from .config import AsposeConfig
from .errors import AsposePdfToolError

__all__ = [
    "convert_pdf",
    "convert_pdf_to_pdfa",
    "format_pdfa_version",
    "list_pdfa_versions",
    "merge_pdfs",
    "normalize_pdfa_version",
    "split_pdf",
    "supported_pdfa_versions",
]


def convert_pdf(
    name: str,
    out_path: str,
    folder: str | None = None,
    storage: str | None = None,
    *,
    api: Any | None = None,
    config: AsposeConfig | None = None,
) -> dict[str, Any]:
    """Convert a PDF to DOCX, XLSX, or PPTX and save it in Aspose storage."""

    name = _remote_path(name, "PDF name", require_pdf=True)
    out_path = _remote_path(out_path, "Output path")
    suffix = PurePosixPath(out_path).suffix.lower()
    methods = {
        ".docx": "put_pdf_in_storage_to_doc",
        ".xlsx": "put_pdf_in_storage_to_xlsx",
        ".pptx": "put_pdf_in_storage_to_pptx",
    }
    if suffix not in methods:
        raise AsposePdfToolError(
            "Output path must end in .docx, .xlsx, or .pptx.", code="validation_error"
        )
    folder = None if folder is None else _remote_folder(folder, "Document folder")
    pdf_api, cfg = _api_and_config(api, config)
    effective_storage = _storage(storage, cfg)

    options = {"format": DocFormat.DOCX} if suffix == ".docx" else {}
    response = _call_api(
        getattr(pdf_api, methods[suffix]),
        name,
        out_path,
        folder=folder,
        storage=effective_storage,
        **options,
    )
    return {
        "name": name,
        "out_path": out_path,
        "format": suffix[1:],
        "folder": folder,
        "storage": effective_storage,
        "result": to_plain_data(response),
    }
