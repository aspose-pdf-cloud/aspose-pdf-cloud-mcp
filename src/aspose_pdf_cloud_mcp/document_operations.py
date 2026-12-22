"""PDF merge, split, conversion, password, and form field operations."""

import base64
from collections.abc import Mapping, Sequence
from pathlib import PurePosixPath
from typing import Any

from asposepdfcloud import CryptoAlgorithm, DocFormat, Field, Fields, FieldType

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
    "change_pdf_password",
    "convert_pdf",
    "convert_pdf_to_pdfa",
    "decrypt_pdf",
    "encrypt_pdf",
    "fill_form_fields",
    "format_pdfa_version",
    "list_form_fields",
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


def _encoded_password(value: str, field: str) -> str:
    """Encode a password as the SDK expects, without trimming or echoing it."""

    if not value:
        raise AsposePdfToolError(f"{field} must not be empty.", code="validation_error")
    if "\x00" in value:
        raise AsposePdfToolError(
            f"{field} contains an invalid character.", code="validation_error"
        )
    return base64.b64encode(value.encode("utf-8")).decode("ascii")


def _crypto_algorithm(value: str) -> str:
    supported = {
        item.lower(): item
        for item in (
            CryptoAlgorithm.RC4X40,
            CryptoAlgorithm.RC4X128,
            CryptoAlgorithm.AESX128,
            CryptoAlgorithm.AESX256,
        )
    }
    algorithm = supported.get(value.strip().lower())
    if algorithm is None:
        raise AsposePdfToolError(
            f"Encryption algorithm must be one of: {', '.join(supported.values())}.",
            code="validation_error",
        )
    return algorithm


def encrypt_pdf(
    name: str,
    user_password: str,
    owner_password: str,
    algorithm: str = "AESx256",
    folder: str | None = None,
    storage: str | None = None,
    *,
    api: Any | None = None,
    config: AsposeConfig | None = None,
) -> dict[str, Any]:
    """Password-protect a PDF in Aspose storage, replacing the stored file."""

    name = _remote_path(name, "PDF name", require_pdf=True)
    folder = None if folder is None else _remote_folder(folder, "Document folder")
    encoded_user = _encoded_password(user_password, "User password")
    encoded_owner = _encoded_password(owner_password, "Owner password")
    algorithm = _crypto_algorithm(algorithm)
    pdf_api, cfg = _api_and_config(api, config)
    effective_storage = _storage(storage, cfg)
    response = _call_api(
        pdf_api.post_encrypt_document_in_storage,
        name,
        encoded_user,
        encoded_owner,
        algorithm,
        folder=folder,
        storage=effective_storage,
    )
    return {
        "name": name,
        "algorithm": algorithm,
        "folder": folder,
        "storage": effective_storage,
        "result": to_plain_data(response),
    }


def decrypt_pdf(
    name: str,
    password: str,
    folder: str | None = None,
    storage: str | None = None,
    *,
    api: Any | None = None,
    config: AsposeConfig | None = None,
) -> dict[str, Any]:
    """Remove password protection from a PDF, replacing the stored file."""

    name = _remote_path(name, "PDF name", require_pdf=True)
    folder = None if folder is None else _remote_folder(folder, "Document folder")
    encoded = _encoded_password(password, "Password")
    pdf_api, cfg = _api_and_config(api, config)
    effective_storage = _storage(storage, cfg)
    response = _call_api(
        pdf_api.post_decrypt_document_in_storage,
        name,
        encoded,
        folder=folder,
        storage=effective_storage,
    )
    return {
        "name": name,
        "folder": folder,
        "storage": effective_storage,
        "result": to_plain_data(response),
    }


def change_pdf_password(
    name: str,
    owner_password: str,
    new_user_password: str,
    new_owner_password: str,
    folder: str | None = None,
    storage: str | None = None,
    *,
    api: Any | None = None,
    config: AsposeConfig | None = None,
) -> dict[str, Any]:
    """Replace both passwords of a protected PDF in Aspose storage."""

    name = _remote_path(name, "PDF name", require_pdf=True)
    folder = None if folder is None else _remote_folder(folder, "Document folder")
    encoded_owner = _encoded_password(owner_password, "Owner password")
    encoded_new_user = _encoded_password(new_user_password, "New user password")
    encoded_new_owner = _encoded_password(new_owner_password, "New owner password")
    pdf_api, cfg = _api_and_config(api, config)
    effective_storage = _storage(storage, cfg)
    response = _call_api(
        pdf_api.post_change_password_document_in_storage,
        name,
        encoded_owner,
        encoded_new_user,
        encoded_new_owner,
        folder=folder,
        storage=effective_storage,
    )
    return {
        "name": name,
        "folder": folder,
        "storage": effective_storage,
        "result": to_plain_data(response),
    }


def _form_fields(response: Any) -> list[dict[str, Any]]:
    plain = to_plain_data(response)
    fields = plain.get("fields") if isinstance(plain, dict) else None
    items = fields.get("list") if isinstance(fields, dict) else None
    return [
        {
            "name": item.get("name"),
            "type": item.get("type"),
            "values": item.get("values") or [],
            "selected_items": item.get("selected_items") or [],
        }
        for item in items or []
        if isinstance(item, dict)
    ]


def list_form_fields(
    name: str,
    folder: str | None = None,
    storage: str | None = None,
    *,
    api: Any | None = None,
    config: AsposeConfig | None = None,
) -> dict[str, Any]:
    """List form fields with their types and current values."""

    name = _remote_path(name, "PDF name", require_pdf=True)
    folder = None if folder is None else _remote_folder(folder, "Document folder")
    pdf_api, cfg = _api_and_config(api, config)
    effective_storage = _storage(storage, cfg)
    response = _call_api(
        pdf_api.get_fields, name, folder=folder, storage=effective_storage
    )
    return {
        "name": name,
        "folder": folder,
        "storage": effective_storage,
        "fields": _form_fields(response),
    }


def _filled_field(current: dict[str, Any], value: str | bool | Sequence[str]) -> Field:
    name, field_type = current["name"], current["type"]
    if field_type == FieldType.LIST:
        # For choice fields `values` holds the options, and the selection is a
        # list of one-based option numbers.
        choices = [value] if isinstance(value, str | bool) else list(value)
        options = current["values"]
        if not choices or any(choice not in options for choice in choices):
            raise AsposePdfToolError(
                f"Form field '{name}' accepts only these options: {', '.join(options)}.",
                code="validation_error",
            )
        return Field(
            name=name,
            type=field_type,
            values=options,
            selected_items=[options.index(choice) + 1 for choice in choices],
        )
    if field_type == FieldType.BOOLEAN:
        text = str(value).lower()
        if text not in {"true", "false"}:
            raise AsposePdfToolError(
                f"Form field '{name}' accepts only true or false.",
                code="validation_error",
            )
        return Field(name=name, type=field_type, values=[text])
    if not isinstance(value, str):
        raise AsposePdfToolError(
            f"Form field '{name}' accepts a single text value.",
            code="validation_error",
        )
    return Field(name=name, type=field_type, values=[value])


def _choice_kinds(pdf_api: Any, name: str, location: dict[str, Any]) -> dict[str, str]:
    """Map choice field names to the SDK's name for their type."""

    kinds = {}
    for kind in ("radio_button", "combo_box", "list_box"):
        response = _call_api(
            getattr(pdf_api, f"get_document_{kind}_fields"), name, **location
        )
        for item in getattr(getattr(response, "fields", None), "list", None) or []:
            kinds[item.full_name] = kind
    return kinds


def _needs_typed_endpoint(update: Field, kind: str | None) -> bool:
    """Tell whether Aspose's generic field update can't store a selection.

    It rejects any selection that includes the last option ("SelectedItems must
    be a subset of Values"), and saves a combo box value as an array, although
    PDF requires a string. The typed endpoints do both correctly, but rebuild the
    field, so other selections keep using the generic update.
    """

    return kind == "combo_box" or len(update.values) in update.selected_items


def _select_options(
    pdf_api: Any, name: str, update: Field, kind: str, location: dict[str, Any]
) -> None:
    field = _call_api(
        getattr(pdf_api, f"get_{kind}_field"), name, update.name, **location
    ).field
    if kind == "list_box":
        field.selected_items = update.selected_items
    else:
        field.selected = update.selected_items[0]
    if kind == "combo_box":
        # Aspose reports this for every combo box but refuses to write it back
        # unless the box is editable, so leave it out.
        field.spell_check = None
    _call_api(
        getattr(pdf_api, f"put_{kind}_field"), name, update.name, field, **location
    )


def fill_form_fields(
    name: str,
    values: Mapping[str, str | bool | Sequence[str]],
    folder: str | None = None,
    storage: str | None = None,
    *,
    api: Any | None = None,
    config: AsposeConfig | None = None,
) -> dict[str, Any]:
    """Set form field values by field name, updating the stored PDF.

    Every name and value is checked against the document before anything is written.
    """

    name = _remote_path(name, "PDF name", require_pdf=True)
    folder = None if folder is None else _remote_folder(folder, "Document folder")
    if not values:
        raise AsposePdfToolError(
            "At least one form field value is required.", code="validation_error"
        )
    pdf_api, cfg = _api_and_config(api, config)
    effective_storage = _storage(storage, cfg)
    current = {
        field["name"]: field
        for field in _form_fields(
            _call_api(
                pdf_api.get_fields, name, folder=folder, storage=effective_storage
            )
        )
    }
    missing = [field_name for field_name in values if field_name not in current]
    if missing:
        raise AsposePdfToolError(
            f"Form fields not found in {name}: {', '.join(missing)}.",
            code="validation_error",
        )
    updates = [
        _filled_field(current[field_name], value)
        for field_name, value in values.items()
    ]
    location = {"folder": folder, "storage": effective_storage}
    choices = [update for update in updates if update.type == FieldType.LIST]
    kinds = _choice_kinds(pdf_api, name, location) if choices else {}
    typed = []
    for update in choices:
        kind = kinds.get(update.name)
        if kind in {"radio_button", "combo_box"} and len(update.selected_items) > 1:
            raise AsposePdfToolError(
                f"Form field '{update.name}' accepts a single option.",
                code="validation_error",
            )
        if _needs_typed_endpoint(update, kind):
            if kind is None:
                raise AsposePdfToolError(
                    f"Could not determine the type of form field '{update.name}'.",
                    code="api_error",
                )
            typed.append((update, kind))
    for update, kind in typed:
        _select_options(pdf_api, name, update, kind, location)
    handled = {update.name for update, _ in typed}
    generic = [update for update in updates if update.name not in handled]
    if generic:
        _call_api(pdf_api.put_update_fields, name, Fields(list=generic), **location)
    response = _call_api(pdf_api.get_fields, name, **location)
    return {
        "name": name,
        "folder": folder,
        "storage": effective_storage,
        "updated": list(values),
        "fields": _form_fields(response),
    }
