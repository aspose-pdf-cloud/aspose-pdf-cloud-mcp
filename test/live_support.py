"""Opt-in marker and generated sample PDFs for the live tests."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from pypdf import PdfReader, PdfWriter
from pypdf.generic import (
    DictionaryObject,
    NameObject,
    NumberObject,
    TextStringObject,
)

from aspose_pdf_cloud_mcp.config import ConfigError, load_config


def _credentials_available() -> bool:
    try:
        load_config()
    except ConfigError:
        return False
    return True


def _live_enabled() -> bool:
    return os.getenv("ASPOSE_RUN_LIVE_TESTS", "").strip().lower() in {
        "1",
        "true",
        "yes",
    }


live_credentials = pytest.mark.skipif(
    not _credentials_available() or not _live_enabled(),
    reason=(
        "ASPOSE_CLIENT_ID, ASPOSE_CLIENT_SECRET, and ASPOSE_RUN_LIVE_TESTS=1 "
        "are required for live tests."
    ),
)

TABLE = [["Item", "Price"], ["Apple", "10"], ["Pear", "20"]]
ATTACHMENTS = {"notes.txt": b"first attachment\n", "data.csv": b"a,b\n1,2\n"}
IMAGE_SIZE = (40, 30)


def _stream(content: bytes, entries: str = "") -> bytes:
    header = f"<< {entries} /Length {len(content)} >>\nstream\n".encode()
    return header + content + b"\nendstream"


def _write_pdf(path: Path, objects: list[bytes]) -> Path:
    """Write numbered objects as a PDF; object 1 must be the catalog."""

    data = b"%PDF-1.7\n"
    offsets = []
    for number, body in enumerate(objects, 1):
        offsets.append(len(data))
        data += b"%d 0 obj\n" % number + body + b"\nendobj\n"
    xref = len(data)
    data += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    data += b"".join(b"%010d 00000 n \n" % offset for offset in offsets)
    data += b"trailer\n<< /Size %d /Root 1 0 R >>\n" % (len(objects) + 1)
    data += b"startxref\n%d\n%%%%EOF\n" % xref
    path.write_bytes(data)
    return path


def _text(x: int, y: int, text: str) -> str:
    return f"BT /F1 12 Tf {x} {y} Td ({text}) Tj ET\n"


def text_pdf(path: Path, pages: list[str]) -> Path:
    """One line of text per page."""

    kids = " ".join(f"{4 + 2 * i} 0 R" for i in range(len(pages)))
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        f"<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>".encode(),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    for i, text in enumerate(pages):
        objects += [
            (
                "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
                f"/Resources << /Font << /F1 3 0 R >> >> /Contents {5 + 2 * i} 0 R >>"
            ).encode(),
            _stream(_text(72, 720, text).encode()),
        ]
    return _write_pdf(path, objects)


def content_pdf(path: Path) -> Path:
    """Text, a ruled table, and an image on page 1, plus two attachments."""

    width, height = IMAGE_SIZE
    left, top, column, row = 72, 640, 150, 30
    drawing = _text(72, 720, "Quarterly report")
    for i in range(len(TABLE) + 1):
        drawing += f"{left} {top - i * row} m {left + 2 * column} {top - i * row} l S\n"
    for i in range(3):
        x = left + i * column
        drawing += f"{x} {top} m {x} {top - len(TABLE) * row} l S\n"
    for i, cells in enumerate(TABLE):
        for j, cell in enumerate(cells):
            drawing += _text(left + j * column + 10, top - i * row - 20, cell)
    drawing += f"q {width * 4} 0 0 {height * 4} 72 300 cm /Im1 Do Q\n"
    plain = _write_pdf(
        path,
        [
            b"<< /Type /Catalog /Pages 2 0 R >>",
            b"<< /Type /Pages /Kids [4 0 R] /Count 1 >>",
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
            (
                b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 5 0 R "
                b"/Resources << /Font << /F1 3 0 R >> /XObject << /Im1 6 0 R >> >> >>"
            ),
            _stream(drawing.encode()),
            _stream(
                bytes((200, 30, 30)) * (width * height),
                f"/Type /XObject /Subtype /Image /Width {width} /Height {height} "
                "/ColorSpace /DeviceRGB /BitsPerComponent 8",
            ),
        ],
    )
    writer = PdfWriter(clone_from=PdfReader(plain))
    for name, data in ATTACHMENTS.items():
        attachment = writer.add_attachment(name, data).pdf_object
        # Aspose can't describe an attachment that has no dates.
        attachment["/EF"]["/F"].get_object()[NameObject("/Params")] = DictionaryObject(
            {
                NameObject("/Size"): NumberObject(len(data)),
                NameObject("/CreationDate"): TextStringObject("D:20260101000000Z"),
                NameObject("/ModDate"): TextStringObject("D:20260101000000Z"),
            }
        )
    writer.write(path)
    return path


def form_pdf(path: Path) -> Path:
    """A text box, check box, radio group, list box, and combo box, all unset."""

    widget = "/Type /Annot /Subtype /Widget /P 4 0 R /F 4"
    options = "/Opt [(red) (green) (blue)] /DA (/F1 12 Tf 0 g)"

    def button(state: str, y: int, entries: str) -> bytes:
        return (
            f"<< {widget} {entries} /Rect [200 {y} 215 {y + 15}] /AS /Off "
            f"/AP << /N << /{state} 13 0 R /Off 14 0 R >> >> >>"
        ).encode()

    appearance = "/Type /XObject /Subtype /Form /BBox [0 0 15 15]"
    return _write_pdf(
        path,
        [
            (
                b"<< /Type /Catalog /Pages 2 0 R /AcroForm << /Fields [6 0 R 7 0 R 8 0 R "
                b"11 0 R 12 0 R] /DA (/F1 12 Tf 0 g) /DR << /Font << /F1 3 0 R >> >> >> >>"
            ),
            b"<< /Type /Pages /Kids [4 0 R] /Count 1 >>",
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
            (
                b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 5 0 R "
                b"/Resources << /Font << /F1 3 0 R >> >> "
                b"/Annots [6 0 R 7 0 R 9 0 R 10 0 R 11 0 R 12 0 R] >>"
            ),
            _stream(_text(72, 780, "Form").encode()),
            f"<< {widget} /FT /Tx /T (Full Name) /DA (/F1 12 Tf 0 g) "
            "/Rect [200 700 400 720] >>".encode(),
            button("Yes", 660, "/FT /Btn /T (Agree) /V /Off"),
            b"<< /FT /Btn /Ff 49152 /T (Size) /V /Off /Kids [9 0 R 10 0 R] >>",
            button("Small", 620, "/Parent 8 0 R"),
            button("Large", 590, "/Parent 8 0 R"),
            f"<< {widget} /FT /Ch /T (Colors) /Ff 2097152 {options} "
            "/Rect [200 500 300 560] >>".encode(),
            f"<< {widget} /FT /Ch /T (Shade) /Ff 131072 {options} "
            "/Rect [200 440 300 460] >>".encode(),
            _stream(b"2 2 11 11 re f", appearance),
            _stream(b"", appearance),
        ],
    )
