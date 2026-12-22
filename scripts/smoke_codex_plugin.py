"""Exercise the plugin's configured executable over MCP without cloud calls."""

import asyncio
import json
import tempfile
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import CallToolResult, TextContent

ROOT = Path(__file__).resolve().parents[1]


def tool_payload(result: CallToolResult) -> dict:
    assert not result.is_error, result
    assert result.structured_content is not None, result
    (content,) = result.content
    assert isinstance(content, TextContent), result
    assert json.loads(content.text) == result.structured_content
    return result.structured_content


async def main() -> None:
    config = json.loads(
        (ROOT / "plugins/aspose-pdf-cloud/.mcp.json").read_text(encoding="utf-8")
    )
    server = config["mcpServers"]["aspose_pdf_cloud"]
    with tempfile.TemporaryDirectory(prefix="apdf plugin smoke ") as cwd:
        parameters = StdioServerParameters(
            command=server["command"],
            args=server["args"],
            cwd=cwd,
            env={name: "" for name in server["env_vars"]},
        )
        async with (
            asyncio.timeout(30),
            stdio_client(parameters) as (read, write),
            ClientSession(read, write) as session,
        ):
            initialized = await session.initialize()
            tools = await session.list_tools()
            assert {
                "convert_pdf",
                "encrypt_pdf",
                "decrypt_pdf",
                "change_pdf_password",
                "list_form_fields",
                "fill_form_fields",
                "list_pdfa_versions",
                "list_files",
            } <= {
                tool.name for tool in tools.tools
            }
            conversion = tool_payload(
                await session.call_tool(
                    "convert_pdf", {"name": "sample.pdf", "out_path": "sample.txt"}
                )
            )
            assert conversion.keys() == {"ok", "error"}
            assert conversion["ok"] is False
            assert conversion["error"]["code"] == "validation_error"
            versions = tool_payload(await session.call_tool("list_pdfa_versions"))
            assert versions.keys() == {"ok", "data"}
            assert versions["ok"] is True
            assert versions["data"]["versions"]
            files = tool_payload(await session.call_tool("list_files", {"path": "/"}))
            assert files.keys() == {"ok", "error"}
            assert files["ok"] is False
            assert files["error"]["code"] == "configuration_error"
            print(f"Plugin MCP smoke passed with {initialized.server_info.version}")


if __name__ == "__main__":
    asyncio.run(main())
