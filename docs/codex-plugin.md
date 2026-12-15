# Aspose PDF Cloud for Codex

The repo marketplace offers the Aspose PDF Cloud plugin for local Codex
sessions. It registers the existing `apdf mcp serve` command and loads the
bundled Aspose PDF Cloud skill.

## Install

1. Install Python 3.11 or later and install the Aspose PDF Cloud package from
   the checkout that contains this plugin. Run these commands at the repo root.

   ```powershell
   python -m pip install -e .
   apdf --help
   ```

   For development, install the `.[dev]` extra as described in
   [the development guide](development.md).
   Make the Python Scripts directory available on the PATH of the process
   that starts Codex. On macOS and Linux, use the corresponding bin directory.

2. Set `ASPOSE_CLIENT_ID` and `ASPOSE_CLIENT_SECRET` in the environment
   that launches Codex. Set `ASPOSE_STORAGE_NAME`, `ASPOSE_BASE_URL`, and
   `ASPOSE_SELF_HOST` when needed. The plugin forwards these settings to
   MCP. Restart Codex after changing its environment. See
   [credential handling](security.md).

3. In Codex desktop, open the trusted repo and, after restarting the app,
   choose **Aspose PDF Cloud** in the Plugins Directory and install the
   plugin. From the repository root, Codex CLI can install it with:

   ```powershell
   codex plugin marketplace add .
   codex plugin add aspose-pdf-cloud@aspose-pdf-cloud
   ```

4. Open a new local session and ask Aspose PDF Cloud to list the supported
   PDF/A versions. This checks MCP startup without credentials or cloud calls.
   In the CLI, `codex mcp list` confirms the server registration.

## Switch from manual MCP setup

Disable or back up your manual `[mcp_servers.aspose_pdf_cloud]` entry before
enabling the plugin. If you installed the standalone Aspose skill, disable it
in Codex or move it outside the skills directory to prevent duplicate
discovery. To revert, disable the plugin and restore the
[manual MCP entry](mcp-config.md#codex-manual-setup) and standalone skill.

Remove the plugin from the Plugins Directory or run:

```powershell
codex plugin remove aspose-pdf-cloud@aspose-pdf-cloud
```

## Troubleshoot

- If MCP cannot start, run `Get-Command apdf` and `apdf --help` in the
  environment you use to launch Codex. If the executable is missing there,
  add the Python Scripts directory to PATH and restart Codex.
- If storage calls return `configuration_error`, verify that both required
  settings are available to the Codex process. Keep credential values out of
  the plugin files. Use absolute paths for local inputs and outputs since the
  MCP process working directory is controlled by the client.
- If the marketplace is missing, check that the repo is trusted, restart
  Codex, and check the marketplace list. Start a new session after installing,
  updating, or disabling the plugin.

## Maintain the package

Edit the skill under `src/aspose_pdf_cloud_mcp/resources/skills/` and then run
`python scripts/sync_plugin_skill.py`. CI checks that the plugin copy and the
Python resource match and starts the packaged MCP server without credentials.
The plugin manifest version tracks the plugin independently of the Git-based
Python package version.
