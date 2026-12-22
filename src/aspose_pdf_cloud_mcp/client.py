"""Aspose.PDF SDK client factory."""

from __future__ import annotations

import asposepdfcloud

from .config import AsposeConfig, load_config
from .errors import redact_http_logs


def create_pdf_api(config: AsposeConfig | None = None) -> asposepdfcloud.PdfApi:
    """Create an authenticated Aspose PdfApi instance."""

    redact_http_logs()
    cfg = config or load_config()
    api_client = asposepdfcloud.ApiClient(
        cfg.client_secret,
        cfg.client_id,
        cfg.base_url,
        cfg.self_host,
    )
    return asposepdfcloud.PdfApi(api_client)
