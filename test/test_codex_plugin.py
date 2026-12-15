"""Check that the repo marketplace installs a complete Codex plugin."""

import json
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_marketplace_plugin_wiring():
    marketplace = json.loads(
        (ROOT / ".agents/plugins/marketplace.json").read_text(encoding="utf-8")
    )
    (entry,) = marketplace["plugins"]
    assert entry["source"]["source"] == "local"
    source_path = entry["source"]["path"]
    assert source_path.startswith("./")
    plugin = (ROOT / source_path).resolve()
    assert plugin.is_relative_to(ROOT)

    manifest = json.loads(
        (plugin / ".codex-plugin/plugin.json").read_text(encoding="utf-8")
    )
    assert manifest["name"] == entry["name"] == "aspose-pdf-cloud"
    assert manifest["version"]
    assert manifest["skills"] == "./skills/"
    assert (plugin / manifest["skills"] / "aspose-pdf-cloud-mcp/SKILL.md").is_file()
    assert manifest["mcpServers"] == "./.mcp.json"
    config = json.loads((plugin / manifest["mcpServers"]).read_text(encoding="utf-8"))
    with (ROOT / "examples/codex-mcp-config.toml").open("rb") as config_file:
        manual = tomllib.load(config_file)["mcp_servers"]["aspose_pdf_cloud"]
    assert config["mcpServers"] == {
        "aspose_pdf_cloud": {**manual, "type": "stdio", "command": "apdf"}
    }


def test_plugin_skill_matches_python_package():
    subprocess.run(
        [sys.executable, str(ROOT / "scripts/sync_plugin_skill.py"), "--check"],
        check=True,
    )
