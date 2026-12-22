# Aspose.PDF Cloud CLI + MCP Tools

Aspose.PDF Cloud CLI exposes Aspose PDF Cloud storage and PDF operations through
both a command-line interface and an MCP server.

This repository also includes a Codex plugin that bundles the MCP server
configuration and agent skill. See [CHANGELOG.md](CHANGELOG.md) for release notes.

## How to Get Your Aspose.PDF Cloud Credentials

1. Go to the [Dashboard](https://dashboard.aspose.cloud/).
2. After logging in, navigate to the **Applications** section in the main menu.
3. Select the first (default) application or create a new one.
4. Copy the **Client ID** and **Client Secret** for later use.

## Installation

Requires Python 3.11 or later. The package uses Aspose.PDF Cloud SDK 26.x
and MCP Python SDK 2.x. Pip installs these dependencies automatically.

Install from PyPI:

```powershell
python -m pip install aspose-pdf-cloud-mcp
```

Check that the CLI is available:

```powershell
aspose-pdf-cloud-cli --help
apdf --help
```

For local development from a checkout:

```powershell
python -m pip install -e ".[dev]"
```

## Configuration

Set credentials before running CLI commands or the MCP server. The easiest
local setup path is:

```powershell
apdf auth login
apdf auth status
apdf auth test
```

You can also set credentials directly in your shell:

```powershell
$env:ASPOSE_CLIENT_ID = "your-client-id"
$env:ASPOSE_CLIENT_SECRET = "your-client-secret"
```

Optional environment variables:

- `ASPOSE_STORAGE_NAME`: default Aspose storage name.
- `ASPOSE_BASE_URL`: alternate Aspose PDF Cloud base URL.
- `ASPOSE_SELF_HOST`: set to `1`, `true`, `yes`, or `on` for self-hosted use.

You can also create a local `.env` file. See
[`.env.example`](https://github.com/aspose-pdf-cloud/aspose-pdf-cloud-mcp/blob/main/.env.example) for a template. Environment variables take
precedence over `.env` values.

## CLI Usage

The canonical executable is `aspose-pdf-cloud-cli`. A shorter `apdf` alias is
also installed for convenience.

```powershell
aspose-pdf-cloud-cli storage list /
aspose-pdf-cloud-cli auth status
aspose-pdf-cloud-cli auth test
aspose-pdf-cloud-cli storage upload .\sample.pdf /sample.pdf
aspose-pdf-cloud-cli storage download /sample.pdf .\sample.pdf
aspose-pdf-cloud-cli storage download /sample.pdf .\sample.pdf --overwrite
aspose-pdf-cloud-cli pdf merge merged.pdf /a.pdf /b.pdf /c.pdf
aspose-pdf-cloud-cli pdf merge merged.pdf --from-folder /contracts
aspose-pdf-cloud-cli pdf split sample.pdf
aspose-pdf-cloud-cli pdf split sample.pdf --ranges 1-3,4,5-8
aspose-pdf-cloud-cli pdf pdfa-versions
aspose-pdf-cloud-cli pdf convert-pdfa sample.pdf /archive/sample-pdfa.pdf --pdfa-version PDF/A-1B
aspose-pdf-cloud-cli pdf convert-pdfa sample.pdf /archive/sample-pdfa.pdf --type PDFA3B
aspose-pdf-cloud-cli pdf convert sample.pdf /archive/sample.docx
aspose-pdf-cloud-cli pdf convert sample.pdf /archive/sample.xlsx
aspose-pdf-cloud-cli pdf convert sample.pdf /archive/sample.pptx
aspose-pdf-cloud-cli pdf encrypt sample.pdf
aspose-pdf-cloud-cli pdf change-password sample.pdf
aspose-pdf-cloud-cli pdf decrypt sample.pdf
aspose-pdf-cloud-cli pdf list-fields form.pdf
aspose-pdf-cloud-cli pdf fill-fields form.pdf --field "Full Name=Ann Lee" --field "Agree=true"
aspose-pdf-cloud-cli pdf extract-text sample.pdf --output sample.txt
aspose-pdf-cloud-cli pdf extract-text sample.pdf --output sample.txt --overwrite
aspose-pdf-cloud-cli pdf extract-tables sample.pdf --output tables.json
aspose-pdf-cloud-cli pdf extract-tables sample.pdf --pages 1,3,4-7,10 --output tables.json
aspose-pdf-cloud-cli pdf list-images sample.pdf
aspose-pdf-cloud-cli pdf extract-images sample.pdf /extracted-images
aspose-pdf-cloud-cli pdf extract-images sample.pdf /extracted-images --pages 1,3,7-10
aspose-pdf-cloud-cli pdf extract-image sample.pdf 1 1 /extracted-images
aspose-pdf-cloud-cli mcp serve
```

The `pdf convert` command selects the format from the output extension and
saves the converted file in Aspose storage. Use `storage download` to save a
local copy.

## MCP Usage

After installing the package, configure your MCP client to launch:

```powershell
aspose-pdf-cloud-cli mcp serve
```

Codex MCP configuration examples are available in
[docs/mcp-config.md](https://github.com/aspose-pdf-cloud/aspose-pdf-cloud-mcp/blob/main/docs/mcp-config.md), with a copy-pasteable helper at
[examples/codex-mcp-config.toml](https://github.com/aspose-pdf-cloud/aspose-pdf-cloud-mcp/blob/main/examples/codex-mcp-config.toml).

## Codex Plugin

Install **Aspose PDF Cloud** from this repository's Codex marketplace to
register the MCP server and bundled skill together. See
[Codex plugin setup](docs/codex-plugin.md) for prerequisites and migration.

## Codex Prompts

Sample prompts for using this MCP server with Codex are in
[docs/codex-prompts.md](https://github.com/aspose-pdf-cloud/aspose-pdf-cloud-mcp/blob/main/docs/codex-prompts.md).

## Install as an Agent Skill

The package includes an `aspose-pdf-cloud-mcp` skill for Codex and Claude Code.
Install the package first, then install the bundled skill:

```powershell
python -m pip install aspose-pdf-cloud-mcp
aspose-pdf-cloud-cli skill install codex
aspose-pdf-cloud-cli skill install claude-code
```

For Claude Code project-local installation:

```powershell
aspose-pdf-cloud-cli skill install claude-code --project
```

Use `--force` to replace an existing installed copy. More details are in
[docs/agent-skill.md](https://github.com/aspose-pdf-cloud/aspose-pdf-cloud-mcp/blob/main/docs/agent-skill.md).

## Protect PDFs with passwords

These commands change the PDF in Aspose storage **in place**. Keep a copy if
you need the original.

```powershell
apdf pdf encrypt sample.pdf --algorithm AESx256
apdf pdf change-password sample.pdf
apdf pdf decrypt sample.pdf
```

The user password opens the document. The owner password controls permissions
and is needed to change passwords. Algorithms are `AESx256` (default),
`AESx128`, `RC4x128`, and `RC4x40`; use the RC4 options only for old readers.

There is no password option, because command arguments end up in shell history
and process lists. The commands use hidden prompts, or these environment
variables for scripts:

| Command | Variables |
|---------|-----------|
| `encrypt` | `APDF_USER_PASSWORD`, `APDF_OWNER_PASSWORD` |
| `decrypt` | `APDF_PASSWORD` |
| `change-password` | `APDF_OWNER_PASSWORD`, `APDF_NEW_USER_PASSWORD`, `APDF_NEW_OWNER_PASSWORD` |

The MCP tools are `encrypt_pdf(name, user_password, owner_password, algorithm,
folder, storage)`, `decrypt_pdf(name, password, folder, storage)`, and
`change_pdf_password(name, owner_password, new_user_password,
new_owner_password, folder, storage)`. Passwords given to an MCP tool pass
through the AI client and may stay in its chat history, so prefer the CLI for
sensitive ones. See [docs/security.md](https://github.com/aspose-pdf-cloud/aspose-pdf-cloud-mcp/blob/main/docs/security.md).

## Fill PDF form fields

```powershell
apdf pdf list-fields form.pdf
apdf pdf fill-fields form.pdf --field "Full Name=Ann Lee" --field "Agree=true" --field "Color=green"
```

`list-fields` prints each field's `name`, `type`, `values`, and
`selected_items` as JSON. `fill-fields` updates the stored PDF in place:

- `Text` fields take text.
- `Boolean` fields (check boxes) take `true` or `false`.
- `List` fields (radio buttons, list boxes, combo boxes) take the text of an
  option from `values`. Repeat `--field` with the same name to select several.

Unknown fields and invalid values are rejected before anything is written.
The MCP tools are `list_form_fields(name, folder, storage)` and
`fill_form_fields(name, values, folder, storage)`, where `values` maps field
names to text, `true`/`false`, or a list of options.

## Extract PDF attachments

The PDF must already be in Aspose storage. List embedded files, download one
by its one-based index, or download all of them:

```powershell
apdf pdf list-attachments sample.pdf
apdf pdf extract-attachment sample.pdf 1 ./report.txt
apdf pdf extract-attachments sample.pdf ./attachments
```

All three commands support `--folder` and `--storage`. Extraction writes local
files and refuses existing outputs unless `--overwrite` is specified. Bulk
extraction prefixes filenames with their index (for example `1-report.txt`),
preserving duplicate names safely. Unsafe embedded filenames are rejected
before downloads. Empty PDFs produce an empty list. Each local file is written
atomically; a later download failure can leave earlier completed files.

Equivalent MCP tools are `list_attachments(name, folder, storage)`,
`extract_attachment(name, index, local_path, folder, storage, overwrite)`, and
`extract_attachments(name, output_dir, folder, storage, overwrite)`. Listing
returns `attachments` with metadata and `index`; single extraction returns
`local_path`; bulk extraction returns `attachments`, `output_dir`, and `files`.
These tools use the standard MCP success/error envelope.
