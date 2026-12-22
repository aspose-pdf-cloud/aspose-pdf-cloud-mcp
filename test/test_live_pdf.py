"""PDF operations checked against the real Aspose service with generated files.

Results are downloaded and read back with pypdf or zipfile, so these tests do not
rely on Aspose to confirm its own output.
"""

from __future__ import annotations

import uuid
import warnings
import zipfile
from pathlib import Path

import pytest
from live_support import (
    ATTACHMENTS,
    IMAGE_SIZE,
    TABLE,
    content_pdf,
    form_pdf,
    live_credentials,
    text_pdf,
)
from pypdf import PasswordType, PdfReader

from aspose_pdf_cloud_mcp import operations
from aspose_pdf_cloud_mcp.client import create_pdf_api
from aspose_pdf_cloud_mcp.config import load_config
from aspose_pdf_cloud_mcp.errors import AsposePdfToolError

pytestmark = [pytest.mark.live, live_credentials]

# Base64 of these values contains "+", "/", and "=", which need URL encoding.
USER = "user>>?1"
OWNER = "owner~~~pass?"
NEW_USER = "new-user>>?"
NEW_OWNER = "new-owner~~~"


class Cloud:
    """A unique remote folder and the local files that go with it."""

    def __init__(self, local: Path) -> None:
        self.config = load_config()
        self.api = create_pdf_api(self.config)
        self.folder = f"aspose-pdf-cloud-cli-live/{uuid.uuid4()}"
        self.local = local
        self.context = {"api": self.api, "config": self.config}

    def path(self, name: str) -> str:
        return f"{self.folder}/{name}"

    def upload(self, source: Path) -> str:
        operations.upload_file(source, self.path(source.name), **self.context)
        return source.name

    def download(self, remote_path: str) -> Path:
        target = self.local / f"{uuid.uuid4()}{Path(remote_path).suffix}"
        operations.download_file(remote_path, target, **self.context)
        return target

    def run(self, operation, *args, **kwargs):
        return operation(*args, folder=self.folder, **self.context, **kwargs)

    def names(self, folder: str) -> list[str]:
        items = operations.list_files(folder, **self.context)["items"]["value"] or []
        return [item["name"] for item in items]

    def delete(self) -> None:
        options = {"storage_name": self.config.storage_name, "recursive": True}
        self.api.delete_folder(
            self.folder, **{k: v for k, v in options.items() if v is not None}
        )


@pytest.fixture
def cloud(tmp_path: Path):
    cloud = Cloud(tmp_path)
    yield cloud
    try:
        cloud.delete()
    except Exception as exc:  # noqa: BLE001 - keep the test's own result.
        warnings.warn(
            f"Delete {cloud.folder} from Aspose storage by hand: {type(exc).__name__}",
            stacklevel=1,
        )


def page_texts(path: Path) -> list[str]:
    return [page.extract_text() for page in PdfReader(path).pages]


def assert_pages(path: Path, words: list[str]) -> None:
    texts = page_texts(path)
    assert len(texts) == len(words), texts
    for text, word in zip(texts, words, strict=True):
        assert word in text


def stored_values(path: Path) -> dict[str, object]:
    """Map field names to saved values.

    Aspose adds an empty mapping name to fields it updates, and pypdf's
    get_fields() then files them under that empty name.
    """

    form = PdfReader(path).trailer["/Root"]["/AcroForm"]
    fields = [field.get_object() for field in form["/Fields"]]
    return {field["/T"]: field.get("/V") for field in fields}


@pytest.mark.parametrize("from_folder", [False, True])
def test_merge(cloud, from_folder):
    first = cloud.upload(text_pdf(cloud.local / "a.pdf", ["Alpha", "Bravo"]))
    second = cloud.upload(text_pdf(cloud.local / "b.pdf", ["Charlie"]))
    source = (
        {"inputs": None, "from_folder": cloud.folder}
        if from_folder
        else {"inputs": [cloud.path(first), cloud.path(second)]}
    )

    cloud.run(operations.merge_pdfs, output_name="merged.pdf", **source)

    merged = cloud.download(cloud.path("merged.pdf"))
    assert_pages(merged, ["Alpha", "Bravo", "Charlie"])


@pytest.mark.parametrize(
    "ranges,expected",
    [
        (None, [["Alpha"], ["Bravo"], ["Charlie"]]),
        ("1-2,3", [["Alpha", "Bravo"], ["Charlie"]]),
    ],
)
def test_split(cloud, ranges, expected):
    name = cloud.upload(
        text_pdf(cloud.local / "source.pdf", ["Alpha", "Bravo", "Charlie"])
    )

    result = cloud.run(operations.split_pdf, name, ranges)

    assert len(result["documents"]) == len(expected), result
    parts = sorted(set(cloud.names(cloud.folder)) - {name})
    texts = [page_texts(cloud.download(cloud.path(part))) for part in parts]
    flat = sorted([text.strip() for text in part] for part in texts)
    assert flat == expected


def test_convert_to_pdfa(cloud):
    name = cloud.upload(text_pdf(cloud.local / "source.pdf", ["Alpha"]))

    cloud.run(
        operations.convert_pdf_to_pdfa, name, cloud.path("archive.pdf"), "PDF/A-1b"
    )

    archive = cloud.download(cloud.path("archive.pdf"))
    assert_pages(archive, ["Alpha"])
    metadata = PdfReader(archive).trailer["/Root"]["/Metadata"].get_data()
    assert b"pdfaid" in metadata


@pytest.mark.parametrize(
    "suffix,part",
    [
        ("docx", "word/document.xml"),
        ("xlsx", "xl/workbook.xml"),
        ("pptx", "ppt/presentation.xml"),
    ],
)
def test_convert_to_office(cloud, suffix, part):
    name = cloud.upload(content_pdf(cloud.local / "source.pdf"))
    output = cloud.path(f"converted.{suffix}")

    cloud.run(operations.convert_pdf, name, output)

    with zipfile.ZipFile(cloud.download(output)) as package:
        assert part in package.namelist()
        text = b"".join(
            package.read(item) for item in package.namelist() if item.endswith(".xml")
        )
    assert b"Apple" in text


def test_extract_text_and_tables(cloud):
    name = cloud.upload(content_pdf(cloud.local / "source.pdf"))

    text = cloud.run(operations.extract_text, name)["text"]
    whole = cloud.run(operations.extract_tables, name)["tables"]
    page = cloud.run(operations.extract_tables, name, "1")["tables"]

    assert "Quarterly report" in text
    for tables in (whole, page):
        assert [
            [[cell.strip() for cell in row] for row in table["rows"]]
            for table in tables
        ] == [TABLE]


def test_images(cloud):
    name = cloud.upload(content_pdf(cloud.local / "source.pdf"))

    images = cloud.run(operations.list_images, name)["images"]
    cloud.run(operations.extract_images, name, dest_folder=cloud.path("all"))
    cloud.run(operations.extract_image, name, 1, 1, dest_folder=cloud.path("one"))

    assert [(image["page"], image["index"]) for image in images] == [(1, 1)]
    for folder in ("all", "one"):
        (image_name,) = cloud.names(cloud.path(folder))
        data = cloud.download(cloud.path(f"{folder}/{image_name}")).read_bytes()
        assert data.startswith(b"\x89PNG\r\n\x1a\n")
        width, height = (int.from_bytes(data[i : i + 4], "big") for i in (16, 20))
        # Aspose may resample, so compare the shape rather than the exact size.
        assert width / height == pytest.approx(IMAGE_SIZE[0] / IMAGE_SIZE[1], rel=0.05)


def test_attachments(cloud):
    name = cloud.upload(content_pdf(cloud.local / "source.pdf"))
    output = cloud.local / "attachments"
    output.mkdir()

    listed = cloud.run(operations.list_attachments, name)["attachments"]
    result = cloud.run(operations.extract_attachments, name, output)

    assert {item["name"] for item in listed} == set(ATTACHMENTS)
    contents = {
        Path(file["local_path"]).name.split("-", 1)[1]: Path(
            file["local_path"]
        ).read_bytes()
        for file in result["files"]
    }
    assert contents == ATTACHMENTS


def test_passwords(cloud):
    name = cloud.upload(text_pdf(cloud.local / "source.pdf", ["Alpha"]))

    def check(user: str, owner: str, rejected: str) -> None:
        stored = cloud.download(cloud.path(name))
        assert PdfReader(stored).is_encrypted
        assert PdfReader(stored).decrypt(user) == PasswordType.USER_PASSWORD
        assert PdfReader(stored).decrypt(owner) == PasswordType.OWNER_PASSWORD
        assert PdfReader(stored).decrypt(rejected) == PasswordType.NOT_DECRYPTED

    cloud.run(operations.encrypt_pdf, name, USER, OWNER)
    check(USER, OWNER, NEW_USER)

    with pytest.raises(AsposePdfToolError):
        cloud.run(operations.decrypt_pdf, name, "wrong-password")
    check(USER, OWNER, NEW_USER)

    cloud.run(operations.change_pdf_password, name, OWNER, NEW_USER, NEW_OWNER)
    check(NEW_USER, NEW_OWNER, USER)

    cloud.run(operations.decrypt_pdf, name, NEW_OWNER)
    stored = cloud.download(cloud.path(name))
    assert not PdfReader(stored).is_encrypted
    assert_pages(stored, ["Alpha"])


@pytest.mark.parametrize(
    "algorithm,cipher,bits",
    [
        ("RC4x40", "/V2", 40),
        ("RC4x128", "/V2", 128),
        ("AESx128", "/AESV2", 128),
        ("AESx256", "/AESV3", 256),
    ],
)
def test_encryption_algorithms(cloud, algorithm, cipher, bits):
    name = cloud.upload(text_pdf(cloud.local / "source.pdf", ["Alpha"]))

    cloud.run(operations.encrypt_pdf, name, USER, OWNER, algorithm)

    reader = PdfReader(cloud.download(cloud.path(name)))
    assert reader.decrypt(USER) == PasswordType.USER_PASSWORD
    encryption = reader.trailer["/Encrypt"].get_object()
    assert encryption.get("/Length", 40) == bits
    if encryption["/V"] >= 4:
        assert encryption["/CF"]["/StdCF"]["/CFM"] == cipher
    else:
        assert cipher == "/V2"


def test_list_form_fields(cloud):
    name = cloud.upload(form_pdf(cloud.local / "form.pdf"))

    fields = cloud.run(operations.list_form_fields, name)["fields"]

    found = {field["name"]: field for field in fields}
    assert set(found) == {"Full Name", "Agree", "Size", "Colors", "Shade"}
    assert found["Full Name"]["type"] == "Text"
    assert found["Agree"]["type"] == "Boolean"
    for field in ("Colors", "Shade"):
        assert found[field]["type"] == "List"
        assert found[field]["values"] == ["red", "green", "blue"]


@pytest.mark.parametrize(
    "field,value,stored",
    [
        ("Full Name", "Ada Lovelace", "Ada Lovelace"),
        ("Agree", True, "/Yes"),
        ("Size", "Small", "/Small"),
        ("Size", "Large", "/Large"),
        ("Colors", "green", ["green"]),
        ("Colors", ["red", "green"], ["red", "green"]),
        ("Colors", ["red", "blue"], ["red", "blue"]),
        ("Shade", "green", "green"),
        ("Shade", "blue", "blue"),
    ],
)
def test_fill_form_field(cloud, field, value, stored):
    name = cloud.upload(form_pdf(cloud.local / "form.pdf"))

    cloud.run(operations.fill_form_fields, name, {field: value})

    values = stored_values(cloud.download(cloud.path(name)))
    assert values.pop(field) == stored
    # Nothing else in the form may change.
    assert all(other in (None, "", "/Off") for other in values.values()), values


def test_fill_several_form_fields_at_once(cloud):
    name = cloud.upload(form_pdf(cloud.local / "form.pdf"))
    values = {
        "Full Name": "Ada Lovelace",
        "Agree": True,
        "Size": "Large",
        "Colors": ["green", "blue"],
        "Shade": "red",
    }

    result = cloud.run(operations.fill_form_fields, name, values)

    assert stored_values(cloud.download(cloud.path(name))) == {
        "Full Name": "Ada Lovelace",
        "Agree": "/Yes",
        "Size": "/Large",
        "Colors": ["green", "blue"],
        "Shade": "red",
    }
    selected = {field["name"]: field["selected_items"] for field in result["fields"]}
    assert selected["Size"] == [2]
    assert selected["Colors"] == [2, 3]
    assert selected["Shade"] == [1]
