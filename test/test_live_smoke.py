from __future__ import annotations

import uuid
from pathlib import Path

import pytest
from live_support import live_credentials

from aspose_pdf_cloud_mcp import operations
from aspose_pdf_cloud_mcp.client import create_pdf_api
from aspose_pdf_cloud_mcp.config import load_config

pytestmark = pytest.mark.live


@live_credentials
def test_live_storage_list_root():
    result = operations.list_files("/")

    assert result["path"] == "/"
    assert "items" in result


@live_credentials
def test_live_upload_download_roundtrip(tmp_path: Path):
    config = load_config()
    api = create_pdf_api(config)
    local_source = tmp_path / "source.txt"
    local_download = tmp_path / "downloaded.txt"
    content = f"aspose-pdf-cloud-cli live smoke {uuid.uuid4()}\n"
    remote_path = f"aspose-pdf-cloud-cli-live/{uuid.uuid4()}.txt"
    local_source.write_text(content, encoding="utf-8")

    try:
        upload = operations.upload_file(local_source, remote_path, api=api, config=config)
        download = operations.download_file(remote_path, local_download, api=api, config=config)

        assert upload["remote_path"] == remote_path
        assert download["local_path"] == str(local_download)
        assert local_download.read_text(encoding="utf-8") == content
    finally:
        # The SDK sends storage_name=None as a storage called "None".
        storage = {"storage_name": config.storage_name} if config.storage_name else {}
        api.delete_file(remote_path, **storage)
